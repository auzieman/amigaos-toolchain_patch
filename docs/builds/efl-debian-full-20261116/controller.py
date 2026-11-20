import pathlib,json,subprocess,time,hashlib
B=pathlib.Path('/srv/data1/tabor-build/linux-live-001')
P=B/'submissions/efl-debian-full-20261116-001/project'
W=B/'work/efl-debian-full-20261116-001-controller'
A=B/'work/x-smoke-closure-20261115-001/desktop-services-dependency-audit'
state={'status':'waiting-for-existing-workers','built':False,'installed':False}
def save(): (W/'status.json').write_text(json.dumps(state,indent=2)+'\n')
def run(args,label):
 state['step']=label;save()
 with (W/(label+'.log')).open('w') as log: subprocess.run(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT,check=True)
def script(n,*args):return ['python3',P/'scripts'/n,*args]
try:
 save()
 while any(subprocess.run(['systemctl','is-active','--quiet',u]).returncode==0 for u in ['tabor-desktop-full-intake','tabor-font-cache-retry']):time.sleep(15)
 state['status']='running';save()
 O=B/'work/efl-debian-full-20261116-001'
 planpath=P/'profiles/sbuild/efl-debian-full-20261116-001.json'
 run(script('run-port-build.py','--project',P,'--base',B,'--plan',planpath,'--native-audit',A,'--output',O),'cross')
 prepared=O/'prepared-sources.json'
 assert 'efl' in json.loads(prepared.read_text()), 'EFL source preparation did not succeed'
 ia=B/'work/efl-debian-full-indep-20261116-001-audit'
 run(script('audit-sbuild-dependencies.py','--project',P,'--base',B,'--output',ia,'--reuse-native-audit',A,'--registry',P/'profiles/port-package-overrides.json','--prepared-sources',prepared,'--indep-only','--sources','efl'),'independent-audit')
 plan=json.loads(planpath.read_text());plan.update(build_mode='indep',initial_audit=str(ia.relative_to(B)),initial_audit_sha256=hashlib.sha256((ia/'receipt.json').read_bytes()).hexdigest(),prepared_sources=str(prepared.relative_to(B)),run_prefix='efl-debian-full-indep-20261116-001',unit_prefix='efl-full-indep-001')
 ip=P/'profiles/sbuild/efl-debian-full-indep-20261116-001.json';ip.write_text(json.dumps(plan,indent=2)+'\n')
 run(script('run-ready-sbuild-batch.py','--project',P,'--base',B,'--plan',ip,'--output',B/'work/efl-debian-full-indep-20261116-001'),'independent-build')
 state['status']='finished-review-receipts';save()
except BaseException as e:
 state.update(status='failed',error=str(e));save();raise
