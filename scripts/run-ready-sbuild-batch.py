#!/usr/bin/env python3
"""Dispatch only dose-ready sources, then let sbuild/apt install their build deps.

The Debian solver supplies readiness and dependency explanations. This controller
only bounds concurrency, retains outcomes and rechecks after the artifact pool
changes; it does not implement dependency resolution or execute target programs.
"""
import argparse,collections,hashlib,json,re,shutil,subprocess,threading,time
from pathlib import Path
from build_failure_evidence import archive_failures, disk_full
from bounded_build_dispatch import completed_jobs
from build_retry_policy import retry_decision, queue_views, dependency_progress_retries
from debian.deb822 import Packages, PkgRelation
p=argparse.ArgumentParser(description=__doc__)
for n in ['project','base','plan','output']:p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();plan=json.loads(a.plan.read_text());a.output.mkdir(exist_ok=False)
assert 1<=plan['concurrency']<=12
indep=plan.get('build_mode','cross')=='indep'
registry=json.loads((a.project/plan['registry']).read_text()).get('packages',{}) if plan.get('registry') else {}
scope=json.loads((a.project/'profiles/port-build-scope.json').read_text()) if (a.project/'profiles/port-build-scope.json').exists() else {}
assert not (set(plan['packages']) & set(scope.get('deferred_candidates',{}))), 'Queue contains a deferred scope candidate'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={'status':'running','plan_sha256':sha(a.plan),'items':[],'audits':[],
   'target_execution':False,'target_installation':False,'boot_image_ready':False,'qemu_launched':False}
MIN_FREE_DISK=60*2**30
save_lock=threading.Lock()


def save():
 with save_lock:
  r['latest_items']=list({x['package']:x for x in r['items']}.values())
  (a.output/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
  for name,entries in queue_views(r).items():
   (a.output/(name+'-queue.json')).write_text(json.dumps(entries,indent=2)+'\n')
  view=a.base/'viewport-live-001/current.json'
  if view.parent.exists():
   done=sum(x['status']=='debian-packages-built-not-target-installed' for x in r['items'])
   failed=sum(x['status']=='failed-see-retained-log' for x in r['items'])
   running=[x['package'] for x in r['items'] if x['status']=='running']
   queued=sum(x['status']=='queued' for x in r['items'])
   view.write_text(json.dumps({'iteration':', '.join(running) or r['status'],
    'runtime':f'Debian dependency-ready queue: {done} built, {failed} failed, {queued} ready/queued, {len(r.get("blocked",[]))} dependency-blocked; max {plan["concurrency"]} jobs',
    'viewer':'Package-managed new-image assembly and requested QEMU boot follow build/install acceptance'},indent=2)+'\n')
def scoped(cmd,unit,cpus,memory,logpath):
 with logpath.open('w') as log:
  result=subprocess.run(['systemd-run','--quiet','--wait','--pipe','--collect','--unit='+unit,
   '--property=CPUQuota='+str(cpus*100)+'%','--property=MemoryMax='+memory,'--property=TasksMax=256',*map(str,cmd)],stdout=log,stderr=subprocess.STDOUT).returncode
  if result:
   subprocess.run(['journalctl','--unit='+unit,'--no-pager','-n','30'],stdout=log,stderr=subprocess.STDOUT)
  return result
save()
try:
 defaults=json.loads((a.project/plan['defaults']).read_text())
 profile=json.loads((a.project/'profiles/images/debian-package-builder.json').read_text())
 audit=a.base/plan['initial_audit'];pr=json.loads((audit/'receipt.json').read_text())
 assert pr['status']=='debian-dependency-audit-completed'
 assert sha(audit/'NativePackages')==pr['native_packages_sha256']
 assert pr.get('build_mode','cross')==('indep' if indep else 'cross')
 assert sha(audit/'receipt.json')==plan['initial_audit_sha256']
 attempted=set()
 for wave in range(1,len(plan['packages'])+1):
  report=json.loads((audit/'dependency-report.json').read_text())
  assert sha(audit/'dependency-report.yaml')==pr['report_sha256']
  ready={x['package'] for x in report['report'] if x['status']=='ok'}
  architecture={x['package']:x['architecture'] for x in report['report']}
  role_holds=[]
  if pr.get('cross_role_preflight_sha256'):
   role_file=audit/'cross-role-preflight.json';assert sha(role_file)==pr['cross_role_preflight_sha256']
   role_holds=json.loads(role_file.read_text())['holds']
  r['role_holds']=[x for x in role_holds if x['package'] in plan['packages'] and x['package'] not in attempted]
  ready-={x['package'] for x in r['role_holds']}
  candidates=[n for n in plan['packages'] if n not in attempted and n in ready and (indep or architecture.get(n)!='all')]
  r['blocked']=[x for x in report['report'] if x['package'] in plan['packages'] and x['package'] not in attempted and x['status']=='broken']
  r['data_only_pending']=[] if indep else [n for n in plan['packages'] if n not in attempted and architecture.get(n)=='all']
  if not candidates:break
  assert sha(audit/'build-pool-inputs.json')==pr['pool_inputs_sha256']
  pool=json.loads((audit/'build-pool-inputs.json').read_text());jobs=[];native_requests=set()
  native_keys=set()
  if plan.get('prefetch_frozen_native_archives'):
   assert sha(audit/'NativePackages')==pr['native_packages_sha256']
   with (audit/'NativePackages').open() as stream:
    native_keys={(x['Package'],x['Version'],x['Architecture']) for x in Packages.iter_paragraphs(stream) if x['Architecture'] in ['amd64','all'] and x.get('Filename','').startswith('pool/')}
  for name in candidates:
   attempt_number=1+sum(x['package']==name and bool(x.get('work')) for x in r['items'])
   attempt_label=name if attempt_number==1 else name+'-attempt-'+str(attempt_number)
   attempted.add(name);spec=json.loads(json.dumps(defaults));spec['package']=name
   settings=profile.get('package_inputs',{}).get(name,{})
   for key in ['source_lock','source_cache']:
    spec[key]=settings.get(key,profile[key])
   override=registry.get(name,{})
   if override.get('extra_build_depends'):
    spec['extra_build_depends']=override['extra_build_depends']
   # The target is e500v2; binfmt's generic PowerPC default cannot execute
   # SPE helpers emitted during cross builds (for example GIR scanners).
   if not indep:
    spec['qemu_cpu']=override.get('qemu_cpu','e500v2')
   if override.get('spec'):
    reviewed=json.loads((a.project/override['spec']).read_text())
    assert reviewed['package']==name
    for key in ['source_lock','source_cache','source_patch','quilt_patch_series','omitted_binary_packages','build_input_checks']:
     if key in reviewed:spec[key]=reviewed[key]
   # dose establishes installability; apt owns its own dependency choices.
   # Expose the complete verified SPE archive, including alternative closures.
   solution=next(x for x in report['report'] if x['package']==name)
   spec['build_profiles']=solution.get('build_profiles','nocheck' if indep else 'cross,nocheck')
   spec['bootstrap']=bool(plan.get('bootstrap')) or 'stage1' in spec['build_profiles'].split(',')
   spec['required_full_rebuild']=spec['bootstrap']
   needed={(x['package'],x['version'],x['architecture']) for x in solution['installationset'] if x.get('type')!='src'}
   native_requests.update((name,version) for name,version,arch in needed if (name,version,arch) in native_keys)
   assert sha(audit/'build-pool-artifacts.json')==pr['pool_artifacts_sha256']
   artifacts=json.loads((audit/'build-pool-artifacts.json').read_text());files={}
   for artifact in artifacts:
    files.setdefault(artifact['receipt'],[]).append(artifact)
   selected=[]
   for entry in pool:
    choices=files.get(entry['receipt'],[])
    if choices:selected.append({**entry,'packages':sorted({x['package'] for x in choices}),'files':[x['file'] for x in choices]})
   spec['extra_receipts']=selected
   if plan.get('prefetch_frozen_native_archives'):
    spec['native_archive_recovery']={'audit':str(audit.relative_to(a.base)),'receipt_sha256':sha(audit/'receipt.json')}
   if indep:
    spec.update(indep_only=True,host_architecture='amd64',native_toolchain_inputs=[])
   elif plan.get('arch_only') and name not in plan.get('full_build_sources',[]):
    spec['arch_only']=True
   if name in plan.get('patch_series',{}):spec['quilt_patch_series']=plan['patch_series'][name]
   if name not in plan['configure_cache_sources']:spec.pop('configure_cache',None)
   spec['binary_nmu']=0 if indep else override.get('binary_nmu',0)
   if plan.get('prepared_sources'):
    prepared_inputs=json.loads((a.base/plan['prepared_sources']).read_text())
    if name in prepared_inputs:spec['prepared_source_input']=prepared_inputs[name]
   spec['scope']='Debian dose-ready cross build; apt installs real native/SPE development dependencies before compilation'
   default_jobs=min(8,max(2,32//plan['concurrency']))
   jobs_count=int(plan.get('build_jobs',{}).get(name,default_jobs))
   assert 1<=jobs_count<=12, 'Reviewed per-package build jobs must be between 1 and 12'
   spec['build_jobs']=jobs_count
   fingerprint=hashlib.sha256((json.dumps(spec,sort_keys=True)+sha(a.project/'scripts/run-sbuild-package.py')+sha(a.project/'scripts/meson_gi_cross.py')).encode()).hexdigest()
   hold=retry_decision(name,fingerprint,plan.get('prior_failures',[]),plan.get('max_failed_attempts',2))
   # A reviewed fix for a package at its failure limit earns one more attempt with changed inputs.
   if hold=='failure-limit' and plan.get('reviewed_retries',{}).get(name):hold=None
   if hold:
    r['items'].append({'package':name,'status':'evaluation-required','retry_hold':hold,'input_fingerprint':fingerprint,'wave':wave,'exit':0})
    save();continue
   specpath=a.output/(attempt_label+'-spec.json');specpath.write_text(json.dumps(spec,indent=2)+'\n')
   work=a.base/'work'/(plan['run_prefix']+'-'+attempt_label)
   item={'package':name,'attempt':attempt_number,'log':str(a.output/(attempt_label+'.log')),'work':str(work),'status':'queued','wave':wave,'input_fingerprint':fingerprint};r['items'].append(item);save()
   cmd=['python3',a.project/'scripts/run-sbuild-package.py','--project',a.project,'--base',a.base,'--spec',specpath,'--output',work]
   jobs.append((item,cmd,a.output/(attempt_label+'.log')))
  if not jobs:continue
  if native_requests:
   cache_output=a.output/('native-cache-'+str(wave))
   cmd=['python3',a.project/'scripts/cache-frozen-native-archives.py','--audit',audit,
    '--lock',a.project/defaults.get('native_archive_lock',defaults['base_lock']),'--cache',a.base.parent.parent/'tabor-apt-cache/pool',
    '--output',cache_output,'--exact-file-cdn',*[name+'='+version for name,version in sorted(native_requests)]]
   assert scoped(cmd,plan['unit_prefix']+'-cache-'+str(wave),1,'4G',a.output/('native-cache-'+str(wave)+'.log'))==0, 'Native cache integrity/provenance check failed'
   proof=cache_output/'receipt.json';cache_record=json.loads(proof.read_text())
   assert cache_record['status'] in ['cached','partial-acquisition-failure']
   r.setdefault('native_archive_prefetch',[]).append({'receipt':str(proof),'sha256':sha(proof),'status':cache_record['status']})
   save()
  def start_job(job):
   job[0]['status']='running';save()
  def run_job(job):
   item,cmd,log=job
   # A full build disk fails every build after it; hold the slot until space returns.
   while shutil.disk_usage(a.base).free<MIN_FREE_DISK:
    if item['status']!='waiting-for-disk':item['status']='waiting-for-disk';save()
    time.sleep(60)
   if item['status']=='waiting-for-disk':item['status']='running';save()
   jobs_count=int(plan.get('build_jobs',{}).get(item['package'],default_jobs))
   return scoped(cmd,plan['unit_prefix']+'-'+item['package']+'-attempt-'+str(item['attempt']),jobs_count,str(max(6,2*jobs_count))+'G',log)
  def shared_setup_failed():
   return any(item.get('failure_category')=='pre-sbuild-setup' for item in r['items'])
  new_binary_packages=set()
  for (item,cmd,log),exit_code in completed_jobs(jobs,run_job,plan['concurrency'],start_job,shared_setup_failed):
   item['exit']=exit_code
   if item['exit']==0:
    receipt=Path(item['work'])/'receipt.json';record=json.loads(receipt.read_text())
    assert record['status']=='debian-packages-built-not-target-installed' and record.get('payload_inspection_sha256')
    item.update(status=record['status'],receipt_sha256=sha(receipt))
    new_binary_packages.update(record.get('package_set',{}).get('produced',[]))
    for filename in record.get('packages',{}):
     provides=subprocess.check_output(['dpkg-deb','-f',str(receipt.parent/filename),'Provides'],text=True).strip()
     if provides:new_binary_packages.update(x['name'] for group in PkgRelation.parse_relations(provides) for x in group)
   else:
    item['status']='failed-see-retained-log'
    source_log=Path(item['work'])/'sbuild.log'
    with (source_log if source_log.exists() else Path(item['log'])).open(errors='replace') as f:
     tail=list(collections.deque(f,maxlen=700))
    errors=[s.strip()[:400] for s in tail if re.search(r'error:|FAILED:|undefined reference|cannot find|unsat-dependency:|Fail-Stage:|OOM|oom-kill|Permission denied|^E:|Depends:|trying to overwrite|dpkg: error|Not using sbuild-cross-resolver',s)]
    item['diagnostics']=errors[-8:]
    item['dependency_packages']=sorted(set(re.findall(r'(?:Depends|PreDepends):\s+([a-z0-9][a-z0-9+.-]*)', source_log.read_text(errors='replace') if source_log.exists() else ''.join(tail))))
    item['failure_stage']=next((s.split(':',1)[1].strip() for s in tail if s.startswith('Fail-Stage:')),'needs-review')
    journal=(Path(item['log'])).read_text(errors='replace')[-12000:]
    acquisition=archive_failures(source_log)
    item['archive_diagnostics']=acquisition
    text='\n'.join(errors+acquisition)+journal
    if not source_log.exists():category='pre-sbuild-setup'
    elif re.search(r'oom-kill|OOM killer|Error creating chroot|Permission denied|No space left on device',text) or disk_full(source_log):category='infrastructure'
    elif re.search(r'Syntax error .*apt.conf|apt-utils.*not installed',text):category='build-root-configuration'
    elif acquisition:category='archive-acquisition'
    elif re.search(r'trying to overwrite|dpkg: error processing archive',text):category='package-coinstallation'
    elif item['failure_stage'] in ['install-deps','apt-get-update']:category='dependency-installation'
    elif re.search(r'dh_missing|dh_install:|dpkg-gencontrol:',text):category='packaging'
    elif re.search(r'error:|undefined reference',text):category='source-build'
    else:category='needs-review'
    item['failure_category']=category
   save()
  if shared_setup_failed():
   for item in r['items']:
    if item['status']=='queued':item['status']='not-dispatched-shared-setup-failure'
   save()
  assert not shared_setup_failed(), 'Wrapper failed before sbuild; stop the batch and repair shared setup before more consumers'
  # Recompute with Debian's solver after newly built artifacts become available.
  retries=dependency_progress_retries(r['items'],new_binary_packages)
  if retries:
   attempted.difference_update(retries)
   r.setdefault('dependency_progress_rechecks',[]).append({'wave':wave,'affected_consumers':retries,'new_binary_packages':sorted(new_binary_packages)})
   save()
  pending=[name for name in plan['packages'] if name not in attempted]
  if not pending:
   r['blocked']=[]
   r['data_only_pending']=[]
   break
  next_audit=a.base/'work'/(plan['run_prefix']+'-dependencies-'+str(wave))
  cmd=['python3',a.project/'scripts/audit-sbuild-dependencies.py','--project',a.project,'--base',a.base,'--reuse-native-audit',audit,'--output',next_audit,'--sources',*pending]
  if indep:cmd.append('--indep-only')
  if plan.get('arch_only'):cmd.append('--arch-only')
  for key,flag in [('registry','--registry'),('prepared_sources','--prepared-sources')]:
   if plan.get(key):cmd.extend([flag,str(a.project/plan[key]) if key=='registry' else str(a.base/plan[key])])
  if plan.get('bootstrap'):cmd.append('--bootstrap')
  assert scoped(cmd,plan['unit_prefix']+'-audit',1,'3G',a.output/('audit-'+str(wave)+'.log'))==0
  audit=next_audit;pr=json.loads((audit/'receipt.json').read_text())
  r['audits'].append({'path':str(audit),'receipt_sha256':sha(audit/'receipt.json')});save()
 r['status']='completed-with-deferred-items' if r.get('blocked') or r.get('role_holds') or r.get('data_only_pending') or any(x.get('exit') or x['status'] in ['deferred-unchanged-failure','evaluation-required'] for x in r['latest_items']) else 'completed'
except BaseException as error:r.update(status='interrupted-or-infrastructure-failed',error=str(error));raise
finally:save()
