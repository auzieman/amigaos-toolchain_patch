#!/usr/bin/env python3
"""Ask Debian dose-builddebcheck for cross-build installability and dependency trees.

Use authenticated frozen native indexes and real receipt-pinned SPE packages.
This is metadata-only: it neither compiles nor installs/executes target programs.
"""
import argparse, hashlib, json, lzma, os, shutil, subprocess
from pathlib import Path
from debian.deb822 import Dsc, Release, Packages
import yaml
from compiler_provenance import matches_qualified_compiler
from cross_build_roles import source_role_issues, multiarch_index_risks, invalid_qualifiers, reduce_dependencies
p=argparse.ArgumentParser(description=__doc__)
for n in ['project','base','output']:p.add_argument('--'+n,type=Path,required=True)
p.add_argument('--reuse-native-audit',type=Path)
p.add_argument('--indep-only',action='store_true',help='Native Arch:all/data build dependency audit')
p.add_argument('--arch-only',action='store_true',help='Binary-NMU audit: binNMUs rebuild only arch-dependent packages (sbuild --no-arch-all), so Build-Depends-Indep does not apply')
p.add_argument('--prepared-sources',type=Path)
p.add_argument('--registry',type=Path)
p.add_argument('--bootstrap',action='store_true')
p.add_argument('--sources',nargs='+',help='Limit source requests, retaining the complete verified binary dependency pool')
a=p.parse_args();a.output.mkdir(exist_ok=False)
# Work dirs may be symlinks into the archive disk, so containment is lexical (no .. escape), not resolved.
def in_base(f,base):return Path(os.path.normpath(f.absolute())).is_relative_to(Path(os.path.normpath(base.absolute())))
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def capture(cmd):return subprocess.check_output(list(map(str,cmd)),text=True)
profile=json.loads((a.project/'profiles/images/debian-package-builder.json').read_text())
base_lock=json.loads((a.project/'profiles/trixie-spe-base.lock.json').read_text())
defaults=json.loads((a.project/'profiles/sbuild/libx11.json').read_text())
registry=json.loads(a.registry.read_text()).get('packages',{}) if a.registry else {}
prepared=json.loads(a.prepared_sources.read_text()) if a.prepared_sources else {}
r={'status':'preparing','target_execution':False,'build_mode':'indep' if a.indep_only else 'cross','base_lock_sha256':sha(a.project/'profiles/trixie-spe-base.lock.json'),'indexes':[],'missing_sources':[]}
r['historical_variants_not_indexed']=[]
policy=json.loads((a.project/'profiles/compiler-policy.json').read_text())
try:
 requested=list(dict.fromkeys(a.sources if a.sources is not None else profile['packages']))
 required_specs={}
 for name in requested:
  override=registry.get(name,{})
  spec=json.loads((a.project/override['spec']).read_text()) if override.get('spec') else {}
  required_specs[name]={'package':name,**spec}
 missing=[name for name,spec in required_specs.items() if
          (spec.get('source_patch') or spec.get('quilt_patch_series')) and name not in prepared]
 r['unprepared_patched_sources']=missing
 if missing:
  raise ValueError('Prepare the selected patched DSCs and include their receipt/hash entries in --prepared-sources before dependency audit: '+', '.join(missing))
 native=a.output/'NativePackages'
 if a.reuse_native_audit:
  previous=json.loads((a.reuse_native_audit/'receipt.json').read_text())
  assert previous['status']=='debian-dependency-audit-completed' and previous['base_lock_sha256']==r['base_lock_sha256']
  assert sha(a.reuse_native_audit/'NativePackages')==previous['native_packages_sha256']
  shutil.copyfile(a.reuse_native_audit/'NativePackages',native);r['indexes']=previous['indexes']
  r['native_index_receipt_sha256']=sha(a.reuse_native_audit/'receipt.json')
 else:
  with native.open('wb') as combined:
   for i,repo in enumerate(base_lock['repositories']):
    prefix=repo['url']+'dists/'+repo['suite']+'/'
    release=a.output/(str(i)+'-InRelease')
    subprocess.run(['curl','--fail','--location','--retry','2','--max-time','120','--silent','--show-error',prefix+'InRelease','-o',release],check=True)
    with (a.output/(str(i)+'-signature.log')).open('w') as log:
     subprocess.run(['gpgv','--keyring','/usr/share/keyrings/debian-archive-keyring.gpg',release],stdout=log,stderr=subprocess.STDOUT,check=True)
    record=Release(release.open())
    entry=next(x for x in record['SHA256'] if x['name']=='main/binary-amd64/Packages.xz')
    archive=a.output/(str(i)+'-Packages.xz')
    subprocess.run(['curl','--fail','--location','--retry','2','--max-time','120','--silent','--show-error',prefix+entry['name'],'-o',archive],check=True)
    assert sha(archive)==entry['sha256'] and archive.stat().st_size==int(entry['size'])
    with lzma.open(archive,'rb') as source:shutil.copyfileobj(source,combined)
    combined.write(b'\n')
    r['indexes'].append({'url':prefix,'inrelease_sha256':sha(release),'packages_sha256':sha(archive)})
 r['native_packages_sha256']=sha(native)
 # Gather real successful source-build outputs, not guessed package identities.
 selected={};records={};native_local=[]
 candidates=list(a.base.glob('work/*/receipt.json'))
 explicit_specs={str(a.base/x['receipt']):x for x in defaults['extra_receipts']}
 explicit=set(explicit_specs)
 libc_inputs={str(a.base/x['receipt']) for x in defaults['extra_receipts'] if 'libc6' in x['packages']}
 assert len(libc_inputs)==1, 'Use exactly the reviewed frozen libc input'
 for path in sorted(candidates,key=lambda p:p.stat().st_mtime):
  try:record=json.loads(path.read_text())
  except (ValueError,OSError):continue
  if record.get('status')!='debian-packages-built-not-target-installed':continue
  if record.get('package')=='glibc' and str(path) not in libc_inputs:continue
  if record.get('package') not in profile['packages'] and str(path) not in explicit:continue
  for name,item in record.get('packages',{}).items():
   if not name.endswith('.deb') or name.split('_')[0] in ['libgcc-s1','libstdc++6']:continue
   if record.get('package') not in profile['packages'] and name.split('_')[0] not in explicit_specs[str(path)]['packages']:continue
   f=path.parent/name
   assert in_base(f,a.base) and sha(f)==item['sha256']
   source_name=record.get('package')
   if source_name in profile['packages'] and str(path) not in explicit:
    settings={**profile,**profile.get('package_inputs',{}).get(source_name,{})}
    component=json.loads((a.project/settings['source_lock']).read_text())['components'][source_name]
    expected_version=component['version']
    override=registry.get(source_name,{});retired_reason=None
    if override.get('spec'):
     reviewed=json.loads((a.project/override['spec']).read_text())
     expected_version=reviewed.get('source_patch',{}).get('version',expected_version)
     retired_reason=reviewed.get('prior_versions_not_indexed')
     required_patch=reviewed.get('source_patch',{}).get('sha256')
     if required_patch and record.get('patched_source',{}).get('patch_sha256')!=required_patch:
      # A new same-version source patch does not invalidate previously built
      # dependency providers. Worker reuse still requires matching patch evidence.
      r.setdefault('historical_dependency_providers',[]).append({'file':name,'receipt':str(path.relative_to(a.base)),'reason':'different-source-patch; dependency-provider-only','selected_patch_sha256':required_patch})
    identity=Dsc(capture(['dpkg-deb','-f',f]).splitlines())
    source_field=identity.get('Source',source_name)
    binary_source_version=source_field.split('(',1)[1].rstrip(')') if '(' in source_field else identity['Version']
    if binary_source_version!=expected_version:
     # Reviewed specs may withdraw earlier versions that cannot coinstall with
     # Debian's native Multi-Arch: same packages; receipts are kept, not indexed.
     if retired_reason:
      r['historical_variants_not_indexed'].append({'file':name,'receipt':str(path.relative_to(a.base)),'source_version':binary_source_version,'selected_source_version':expected_version,'reason':retired_reason})
      continue
     inspection=path.parent/'payload-inspection.json'
     inspected=(inspection.is_file() and record.get('payload_inspection_sha256')==sha(inspection) and
                json.loads(inspection.read_text()).get('status')=='package-hashes-and-elf32-big-endian-powerpc-payloads-verified')
     # An independently built Architecture: all data package has no target
     # compiler identity. Accept it only when its own inspected payload has
     # the matching hash and contains no ELF files; apt still selects versions.
     data_only=False
     if inspected and identity.get('Architecture')=='all' and record.get('host_architecture')=='amd64':
      entries=[pkg for src in json.loads(inspection.read_text()).get('sources',[]) for pkg in src.get('packages',[])
               if pkg.get('file')==name and pkg.get('sha256')==item.get('sha256')]
      data_only=any(pkg.get('architecture')=='all' and pkg.get('elf_files')==[] for pkg in entries)
     eligible=((matches_qualified_compiler(record,policy) or data_only) and
               not any(record.get(k) for k in ('bootstrap','bootstrap_assembly','build_root_only','required_full_rebuild')) and
               not ({'stage1','stage2'} & set(record.get('build_profiles','').split(','))) and
               inspected)
     variant={'file':name,'receipt':str(path.relative_to(a.base)),'source_version':binary_source_version,'selected_source_version':expected_version}
     if not eligible:
      r['historical_variants_not_indexed'].append(variant)
      continue
     r.setdefault('historical_dependency_providers',[]).append({**variant,'reason':('inspected-architecture-all-data' if data_only else 'qualified-inspected-prior-version')+'; dependency-provider-only'})
   if capture(['dpkg-deb','-f',f,'Architecture']).strip()=='amd64':
    if not record.get('native_dependency_provider'):continue
    inspection=path.parent/'payload-inspection.json'
    assert sha(inspection)==record['payload_inspection_sha256']
    assert json.loads(inspection.read_text())['status']=='package-hashes-and-native-amd64-payloads-verified'
    native_local.append((name,path,f,record))
    continue
   selected[name]=(path,f,record)
 with native.open('a') as out:
  for name,path,f,record in native_local:
   out.write(capture(['dpkg-deb','-f',f]).strip()+'\n\n')
 r['native_packages_sha256']=sha(native)
 grouped={};binaries=a.output/'SpePackages';artifact_names=set();artifacts=[]
 with binaries.open('w') as out:
  for name,(path,f,record) in sorted(selected.items()):
   text=capture(['dpkg-deb','-f',f]);fields=Dsc(text.splitlines())
   assert fields['Architecture'] in ['all','powerpcspe']
   out.write(text.strip()+'\n\n');artifact_names.add(fields['Package'])
   key=str(path.relative_to(a.base))
   item=grouped.setdefault(key,{'receipt':key,'sha256':sha(path),'packages':[]})
   item['packages'].append(fields['Package'])
   artifacts.append({'receipt':key,'file':name,'package':fields['Package'],'version':fields['Version'],'architecture':fields['Architecture']})
   if fields['Architecture']=='all':item['allow_arch_all']=True
   if record.get('build_root_only'):item['build_root_only']=True
  for name,path,f,record in native_local:
   fields=Dsc(capture(['dpkg-deb','-f',f]).splitlines())
   key=str(path.relative_to(a.base))
   item=grouped.setdefault(key,{'receipt':key,'sha256':sha(path),'packages':[],'native_dependency_provider':True})
   item['packages'].append(fields['Package'])
   artifacts.append({'receipt':key,'file':name,'package':fields['Package'],'version':fields['Version'],'architecture':'amd64'})
  for tool in defaults['native_toolchain_inputs']:
   path=a.base/tool['receipt'];record=json.loads(path.read_text());assert sha(path)==tool['receipt_sha256']
   f=path.parent/tool['file'];assert sha(f)==record['package_sha256'];out.write(capture(['dpkg-deb','-f',f]).strip()+'\n\n')
 pool=list(grouped.values());(a.output/'build-pool-inputs.json').write_text(json.dumps(pool,indent=2)+'\n')
 (a.output/'build-pool-artifacts.json').write_text(json.dumps(artifacts,indent=2)+'\n')
 r['pool_artifacts_sha256']=sha(a.output/'build-pool-artifacts.json')
 version_file=a.output/'multiarch-version-preflight.json'
 version_file.write_text(json.dumps({'scope':'Candidate version pair risks, not a replacement for Debian coinstallation decisions','risks':multiarch_index_risks(native,binaries)},indent=2)+'\n')
 r['multiarch_version_preflight_sha256']=sha(version_file)
 with native.open() as index:native_records=[{k:x[k] for k in ('Package','Version','Architecture','Multi-Arch') if k in x} for x in Packages.iter_paragraphs(index)]
 requested=list(dict.fromkeys(a.sources if a.sources is not None else profile['packages']))
 assert set(requested)<=set(profile['packages']), 'Audit source request outside registered inventory'
 r['requested_sources']=requested
 sources=a.output/'Sources';count=0;source_groups={};source_profiles={};role_holds=[]
 with sources.open('w') as out:
  for name in requested:
   settings={**profile,**profile.get('package_inputs',{}).get(name,{})}
   lock=json.loads((a.project/settings['source_lock']).read_text());component=lock['components'].get(name)
   if not component:r['missing_sources'].append(name);continue
   dsc=a.base/settings['source_cache']/component['dsc']
   if not dsc.exists():r['missing_sources'].append(name);continue
   expected=next(x['sha256'] for x in component['files'] if x['filename']==component['dsc']);assert sha(dsc)==expected
   if name in prepared:
    item=prepared[name];receipt=a.base/item['receipt']
    assert sha(receipt)==item['receipt_sha256']
    proof=json.loads(receipt.read_text());assert proof['status']=='debian-source-prepared-not-built'
    assert proof['source_inputs']==component['files']
    selected=required_specs[name]
    patch=selected.get('source_patch')
    if patch:
     assert proof.get('patched_source',{}).get('patch_sha256')==patch['sha256'] and proof.get('source_version')==patch['version'], 'Prepared source patch/version differs: '+name
    series=selected.get('quilt_patch_series')
    if series:
     assert proof.get('patched_source',{}).get('quilt_series')==series, 'Prepared quilt series differs: '+name
    dsc=receipt.parent/proof['prepared_source']['path']
    assert in_base(dsc,a.base) and sha(dsc)==proof['prepared_source']['sha256']
   source=Dsc(dsc.open());source['Package']=source.pop('Source')
   assert source['Package']==name
   settings=registry.get(name,{})
   profiles='nocheck' if a.indep_only else settings.get('build_profiles','cross,nocheck')
   if a.bootstrap and not a.indep_only:profiles=settings.get('bootstrap_profiles',profiles)
   source_profiles[name]=profiles
   # Same genuine crossbuild-core packages required by our sbuild config.
   core='crossbuild-essential-powerpcspe:native (= '+defaults['cross_core_version']+')'
   if not a.indep_only:source['Build-Depends']=source.get('Build-Depends','')+(', ' if source.get('Build-Depends') else '')+core
   additions=settings.get('extra_build_depends',[])
   if additions:source['Build-Depends']=source.get('Build-Depends','')+(', ' if source.get('Build-Depends') else '')+', '.join(additions)
   issues=source_role_issues(source,profiles,host='amd64' if a.indep_only else 'powerpcspe',exceptions=settings.get('cross_role_exceptions'))
   # dpkg-checkbuilddeps validates qualifiers in native arch:all builds too.
   fields=('Build-Depends','Build-Depends-Indep') if a.indep_only else ('Build-Depends','Build-Depends-Arch') if a.arch_only else ('Build-Depends','Build-Depends-Arch','Build-Depends-Indep')
   deps=', '.join(source[k] for k in fields if source.get(k))
   issues+=invalid_qualifiers(reduce_dependencies(deps,profiles,host='amd64' if a.indep_only else 'powerpcspe'),native_records)
   if issues:role_holds.append({'package':name,'issues':issues})
   probe_dir=a.output/'apt-probe-sources';probe_dir.mkdir(exist_ok=True)
   probe_source=Dsc(str(source).splitlines());probe_source['Source']=probe_source.pop('Package')
   probe_file=probe_dir/(name+'.dsc');probe_file.write_text(str(probe_source)+'\n')
   requests_file=a.output/'build-requests.json'
   requests=json.loads(requests_file.read_text()) if requests_file.exists() else {'schema':'tabor.build-requests.v1','requests':[]}
   requests['requests'].append({'source':name,'version':source['Version'],'dsc':str(probe_file.relative_to(a.output)),'sha256':sha(probe_file),'prepared_source_dsc_sha256':sha(dsc),'build_architecture':'amd64','host_architecture':'amd64' if a.indep_only else 'powerpcspe','profiles':profiles,'binary_mode':'indep-only' if a.indep_only else 'arch-and-indep','extra_build_depends':additions})
   requests_file.write_text(json.dumps(requests,indent=2)+'\n')
   text=str(source)+'\n';out.write(text);source_groups.setdefault(profiles,[]).append(text);count+=1
 role_file=a.output/'cross-role-preflight.json'
 role_file.write_text(json.dumps({'scope':'Active cross dependencies reduced by Dpkg; explicit mixed Python development wrappers and architecture qualifiers dpkg rejects require review before dispatch','holds':role_holds},indent=2)+'\n')
 r['cross_role_preflight_sha256']=sha(role_file)
 r['cross_role_recipe_sha256']=sha(Path(__file__).with_name('cross_build_roles.py'))
 report={'report':[]};commands=[];exits=[]
 for i,(profiles,stanzas) in enumerate(source_groups.items()):
  group=a.output/('Sources-'+str(i));group.write_text(''.join(stanzas))
  cmd=['dose-builddebcheck','--deb-native-arch=amd64','--deb-host-arch='+('amd64' if a.indep_only else 'powerpcspe'),'--deb-profiles='+profiles,*(['--deb-drop-b-d-arch'] if a.indep_only else []),*(['--deb-drop-b-d-indep'] if a.arch_only else []),'--deb-emulate-sbuild','--failures','--successes','--explain',str(native),str(binaries),str(group)]
  with (a.output/('dependency-group-'+str(i)+'.yaml')).open('w') as out,(a.output/('dose-'+str(i)+'.log')).open('w') as err:
   result=subprocess.run(cmd,stdout=out,stderr=err)
  assert result.returncode in [0,1], 'dose tool error; inspect group log'
  partial=yaml.load((a.output/('dependency-group-'+str(i)+'.yaml')).read_text(),Loader=yaml.BaseLoader)
  for item in partial.get('report',[]):item['build_profiles']=profiles
  report['report'].extend(partial.get('report',[]));commands.append(cmd);exits.append(result.returncode)
 (a.output/'dependency-report.yaml').write_text(yaml.safe_dump(report,sort_keys=False))
 (a.output/'dependency-report.json').write_text(json.dumps(report,indent=2)+'\n')
 gaps=a.output/'direct-dev-gap-candidates.json'
 subprocess.run(['python3',str(a.project/'scripts/report-direct-dev-gaps.py'),'--sources',str(sources),'--spe-packages',str(binaries),'--output',str(gaps)],check=True)
 r.update(status='debian-dependency-audit-completed',source_count=count,binary_package_names=len(artifact_names),dose_exit=max(exits,default=0),commands=commands,source_profiles=source_profiles,report_sha256=sha(a.output/'dependency-report.yaml'),pool_inputs_sha256=sha(a.output/'build-pool-inputs.json'))
 r['build_requests_sha256']=sha(a.output/'build-requests.json') if (a.output/'build-requests.json').exists() else None
 r['direct_dev_gap_candidates_sha256']=sha(gaps)
 r['direct_dev_gap_candidate_groups']=len(json.loads(gaps.read_text())['candidate_groups'])
except BaseException as error:
 r.update(status='failed',error=str(error));raise
finally:(a.output/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
