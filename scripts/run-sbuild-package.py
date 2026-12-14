#!/usr/bin/env python3
"""R730 proof using mmdebstrap roots and standard Debian sbuild/unshare.

Only metadata/input retention surrounds sbuild; no custom dependency solver,
installed-state rewriting or manual target package installation is performed.
"""
import argparse,hashlib,json,os,pwd,re,shutil,subprocess
from pathlib import Path
from factory_paths import lexical
from debian.deb822 import Packages, Dsc
from binary_package_completeness import package_set
from prepared_source_reuse import verify_prepared
from build_input_gate import starting_build_hook
from meson_gi_cross import chroot_setup_command as meson_gi_cross_command
from apt_archive_cache import prepare as prepare_apt_cache, retain as retain_apt_cache, refresh as refresh_apt_cache, mapped_root_ids
from native_archive_recovery import requests_for_failure
from sbuild_local_repository import prepare as prepare_local_repository
from shared_sdk_mount import require_read_only as require_read_only_sdk
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--project',type=Path,required=True)
p.add_argument('--base',type=Path,required=True)
p.add_argument('--spec',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();spec=json.loads(a.spec.read_text())
def link_input(src,dst):
 # Verified inputs are immutable; a hard link on the same filesystem costs no space.
 try:os.link(src,dst)
 except OSError:shutil.copyfile(src,dst)
if not spec.get('prepare_only') and spec.get('host_architecture','powerpcspe') == 'powerpcspe':
 policy=json.loads((a.project/'profiles/compiler-policy.json').read_text())
 assert policy['required_gcc_major']==14 and policy['qualification_status']=='passed' and policy.get('qualified_sdk_receipt'), 'SPE compilation blocked pending qualified GCC14 SDK; GCC8 is not permitted'
 assert policy.get('qualified_sdk_receipt_sha256') and spec.get('native_toolchain_inputs'), 'Qualified GCC14 compiler inputs required'
 assert all(x['receipt_sha256']==policy['qualified_sdk_receipt_sha256'] for x in spec['native_toolchain_inputs']), 'Build spec selects an unqualified or obsolete SDK'
base_lock=json.loads((a.project/spec['base_lock']).read_text())
assert spec['uapi_version']==base_lock['target_foundation']['linux_uapi_local'], 'UAPI version differs from frozen base'
assert a.output.resolve().is_relative_to((a.base/'work').resolve())
a.output.mkdir(exist_ok=False)
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
r={'status':'preparing','spec_sha256':sha(a.spec),'recipe_sha256':sha(Path(__file__)),
   'method':'Debian mmdebstrap buildd root and sbuild unshare apt resolver',
   'build_architecture':'amd64','host_architecture':spec.get('host_architecture','powerpcspe'),
   'build_profiles':spec.get('build_profiles','cross,nocheck'),'bootstrap':bool(spec.get('bootstrap')),'required_full_rebuild':bool(spec.get('required_full_rebuild')),
   'target_execution':False,'target_installation':False,'boot_image_ready':False,
   'build_root_only':bool(spec.get('build_root_only')),'bootstrap_assembly':bool(spec.get('bootstrap_assembly')),
   'binary_nmu':int(spec.get('binary_nmu',0)), 'source_inputs':[],'extra_package_inputs':[],'commands':[], 'package':spec['package']}
def save():(a.output/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
def run(cmd,name,env=None,cwd=None):
 r['commands'].append(list(map(str,cmd)));save()
 with (a.output/(name+'.log')).open('w') as log:
  return subprocess.run(list(map(str,cmd)),stdout=log,stderr=subprocess.STDOUT,env=env,cwd=cwd).returncode
class SourcePreparationComplete(Exception):
 pass
try:
 lock=json.loads((a.project/spec['source_lock']).read_text())
 component=lock['components'][spec['package']]
 if spec['package'] in ['linux','glibc']:
  assert component['version']==base_lock['target_foundation'][spec['package']], 'Foundation source version differs from frozen base'
 r['source_version']=component['version'];sources=a.output/'sources';sources.mkdir()
 for entry in component['files']:
  assert Path(entry['filename']).name==entry['filename']
  src=a.base/spec['source_cache']/entry['filename'];assert sha(src)==entry['sha256']
  link_input(src,sources/src.name);r['source_inputs'].append(entry)
 extras=a.output/'extra-packages';extras.mkdir()
 for item in spec['extra_receipts']:
  receipt=a.base/item['receipt'];assert lexical(receipt).is_relative_to(lexical(a.base))
  assert sha(receipt)==item['sha256']
  record=json.loads(receipt.read_text());assert record['status']=='debian-packages-built-not-target-installed'
  assert bool(record.get('build_root_only'))==bool(item.get('build_root_only')), 'Bootstrap-only input requires explicit role'
  assert bool(record.get('native_dependency_provider'))==bool(item.get('native_dependency_provider')), 'Native dependency provider requires explicit role'
  if record.get('build_root_only'):
   assert set(item['packages']) <= {'tabor-spe-libgcc-s1','tabor-spe-libstdc++6','tabor-spe-libatomic1','tabor-spe-libatomic-dev'}
  found=set()
  for name,entry in record['packages'].items():
   if not name.endswith('.deb') or (item.get('files') and name not in item['files']):continue
   assert Path(name).name==name
   package=name.split('_',1)[0]
   if package not in item['packages']:continue
   src=receipt.parent/name;assert sha(src)==entry['sha256']
   assert subprocess.check_output(['dpkg-deb','-f',str(src),'Package'],text=True).strip()==package
   arch=subprocess.check_output(['dpkg-deb','-f',str(src),'Architecture'],text=True).strip()
   assert arch=='powerpcspe' or (arch=='all' and item.get('allow_arch_all')) or (arch=='amd64' and item.get('native_dependency_provider'))
   assert not (extras/name).exists();link_input(src,extras/name)
   found.add(package)
   r['extra_package_inputs'].append({'file':name,'sha256':entry['sha256'],'receipt_sha256':sha(receipt)})
  assert set(item['packages'])==found, 'Requested packages absent from the pinned receipt'
 selected_root_receipt=a.base/spec['native_root_receipt']
 assert sha(selected_root_receipt)==spec['native_root_receipt_sha256']
 shared_sdk=json.loads(selected_root_receipt.read_text()).get('shared_sdk')
 for item in spec.get('native_toolchain_inputs',[]):
  receipt=a.base/item['receipt'];assert sha(receipt)==item['receipt_sha256']
  record=json.loads(receipt.read_text());assert record['status']=='native-toolchain-package-built-not-installed'
  src=receipt.parent/item['file'];assert sha(src)==record['package_sha256']
  assert subprocess.check_output(['dpkg-deb','-f',str(src),'Package'],text=True).strip()=='tabor-spe-toolchain'
  assert subprocess.check_output(['dpkg-deb','-f',str(src),'Architecture'],text=True).strip()=='amd64'
  if shared_sdk:
   assert sha(src)==shared_sdk['package_sha256'] and sha(receipt)==shared_sdk['sdk_receipt_sha256']
  else:link_input(src,extras/src.name)
  r['extra_package_inputs'].append({'file':src.name,'sha256':sha(src),'role':'shared read-only installed compiler' if shared_sdk else 'native SPE cross compiler','receipt_sha256':sha(receipt)})
 if not spec.get('prepare_only') and spec.get('host_architecture','powerpcspe')=='powerpcspe':
  r['compiler']={'gcc_major':14,'sdk_receipt_sha256':policy['qualified_sdk_receipt_sha256']}
 root_receipt=a.base/spec['native_root_receipt'];assert sha(root_receipt)==spec['native_root_receipt_sha256']
 root_record=json.loads(root_receipt.read_text());assert root_record['status']=='native-buildd-root-created'
 assert root_record.get('base_lock_sha256')==sha(a.project/spec['base_lock']), 'Root must match the frozen base lock'
 root_tar=root_receipt.parent/'trixie-amd64.tar';assert sha(root_tar)==root_record['sha256']
 r['native_root_receipt_sha256']=sha(root_receipt);r['native_root_sha256']=sha(root_tar)
 dsc=sources/component['dsc']
 reused_source=False
 if spec.get('prepared_source_input') and not spec.get('prepare_only'):
  dsc,prepared_record=verify_prepared(a.base,spec['prepared_source_input'],component,spec)
  r['prepared_source_input']=spec['prepared_source_input']
  for key in ('patched_source','source_version','upstream_debian_source_version'):
   if key in prepared_record:r[key]=prepared_record[key]
  reused_source=True;save()
 if spec.get('quilt_patch_series') and not reused_source:
  series_spec=spec['quilt_patch_series'];series_path=a.project/series_spec['path']
  assert sha(series_path)==series_spec['sha256']
  series=json.loads(series_path.read_text());assert series['version']==component['version']
  tree=sources/'quilt-source'
  assert run(['dpkg-source','--no-check','-x',dsc,tree],'source-extract')==0
  assert (tree/'debian/source/format').read_text().strip()=='3.0 (quilt)'
  patchdir=tree/'debian/patches';patchdir.mkdir(exist_ok=True)
  quilt_series=patchdir/'series';previous=quilt_series.read_text() if quilt_series.exists() else ''
  for index,item in enumerate(series['patches']):
   patch=a.project/item['path'];assert sha(patch)==item['sha256']
   assert run(['git','-C',tree,'apply','--check',patch],'quilt-patch-check-'+str(index))==0
   name='tabor-'+patch.name;assert not (patchdir/name).exists()
   shutil.copyfile(patch,patchdir/name);previous=previous.rstrip()+'\n'+name+'\n';quilt_series.write_text(previous.lstrip())
   assert run(['quilt','push'],'quilt-patch-apply-'+str(index),env={**os.environ,'QUILT_PATCHES':'debian/patches','QUILT_PATCH_OPTS':'--fuzz=0'},cwd=tree)==0
  patched=sources/'patched-output';patched.mkdir()
  for entry in component['files']:
   if re.search(r'\.orig(?:-[a-zA-Z0-9+.-]+)?\.tar\.',entry['filename']):os.link(sources/entry['filename'],patched/entry['filename'])
  assert run(['dpkg-source','-b',tree],'source-package',env={**os.environ,'XZ_OPT':'-T1'},cwd=patched)==0
  dsc=patched/component['dsc'];assert dsc.exists()
  r['patched_source']={'dsc':str(dsc.relative_to(a.output)),'sha256':sha(dsc),'version':component['version'],'quilt_series':series_spec,'patches':series['patches'],'preserve_debian_version':True}
 if spec.get('source_patch') and not reused_source:
  patch_spec=spec['source_patch'];patch=a.project/patch_spec['path'];assert sha(patch)==patch_spec['sha256']
  tree=sources/'patched-source'
  assert run(['dpkg-source','--no-check','-x',dsc,tree],'source-extract')==0
  assert run(['git','-C',tree,'apply','--check',patch],'source-patch-check')==0
  assert run(['git','-C',tree,'apply',patch],'source-patch')==0
  version=patch_spec['version']
  preserve=bool(patch_spec.get('preserve_debian_version'))
  assert version==component['version'] if preserve else version.startswith(component['version']+'+')
  changelog=tree/'debian/changelog'
  message=patch_spec.get('changelog_entry','Register the SPE userspace UAPI include tuple in normal Debian export.')
  assert '\n' not in message
  entry=(spec['package']+' ('+version+') UNRELEASED; urgency=medium\n\n'
         '  * '+message+'\n\n'
         ' -- Tabor lab <root@localhost>  Mon, 02 Nov 2026 22:00:00 +0000\n\n')
  if not preserve:changelog.write_text(entry+changelog.read_text())
  if patch_spec.get('prepare_debian_control'):
   # Debian Linux explicitly requires control regeneration before automated
   # builds. Its control-real target intentionally returns 1 after success.
   result=run(['make','-f','debian/rules','debian/control'],'source-control-generation',env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},cwd=tree)
   if result:
    message=(a.output/'source-control-generation.log').read_text()
    assert result==2 and 'been generated SUCCESSFULLY.' in message, 'Control generation failed'
   assert run(['make','-f','debian/rules','debian/control'],'source-control-validation',env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},cwd=tree)==0
  destination=sources
  if preserve:
   destination=sources/'debian-patched-output';destination.mkdir()
   for item in component['files']:
    if re.search(r'\.orig(?:-[a-zA-Z0-9+.-]+)?\.tar\.',item['filename']):os.link(sources/item['filename'],destination/item['filename'])
  assert run(['dpkg-source','-b',tree],'source-package',{**os.environ,'XZ_OPT':'-T1'},cwd=destination)==0
  candidates=list(destination.glob('*.dsc')) if preserve else [x for x in sources.glob('*.dsc') if x.name!=component['dsc']]
  assert len(candidates)==1;dsc=candidates[0]
  r['upstream_debian_source_version']=component['version'];r['source_version']=version
  prior_quilt = {k: v for k, v in r.get('patched_source', {}).items() if k in ('quilt_series', 'patches')}
  r['patched_source']={'dsc':str(dsc.relative_to(a.output)),'sha256':sha(dsc),'patch_sha256':sha(patch),'version':version,'preserve_debian_version':preserve}
  r['patched_source'].update(prior_quilt)
 if spec.get('prepare_only'):
  r.update(status='debian-source-prepared-not-built',prepared_source={'path':str(dsc.relative_to(a.output)),'sha256':sha(dsc)})
  raise SourcePreparationComplete()
 owner=pwd.getpwnam('owner')
 cache_base=a.base.parent.parent/'tabor-apt-cache'
 cache_uid,cache_gid=mapped_root_ids('owner')
 archive_cache=prepare_apt_cache(cache_base,a.output.name,root_receipt.parent/'root/var/cache/apt/archives',cache_uid,cache_gid)
 r['apt_archive_cache']={'path':str(archive_cache),'seeded_archives':len(list(archive_cache.glob('*.deb')))}
 local_repository=None
 if list(extras.glob('*.deb')):
  local_repository, repository_record=prepare_local_repository(extras,a.base.parent.parent/'tabor-sbuild-repositories')
  r['local_repository']={'path':str(local_repository),**repository_record};save()
 config=a.output/'sbuild.conf'
 # Large dependency templates must unpack on server storage, not /tmp tmpfs:
 # tmpfs pages count against the package job's memory limit before compilation.
 # Keep this outside the private 0750 project parent: the mapped namespace
 # uid must traverse the temporary path without opening up private sources.
 build_tmp=a.base.parent.parent/'tabor-sbuild-tmp'
 build_tmp.mkdir(exist_ok=True)
 assert not build_tmp.is_symlink() and build_tmp.resolve().is_relative_to(a.base.parent.parent.resolve())
 assert build_tmp.stat().st_dev==a.base.stat().st_dev, 'Build temp must use the data filesystem'
 build_tmp.chmod(0o1777)
 uapi_version=spec['uapi_version']
 assert re.fullmatch(r'[0-9A-Za-z.+:~_-]+',uapi_version)
 core_version=spec.get('cross_core_version','1.0+spe2')
 assert subprocess.run(['dpkg','--validate-version',core_version],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0, 'Invalid cross-build core version'
 core_packages=list(extras.glob('crossbuild-essential-powerpcspe_*.deb'))
 assert any(subprocess.check_output(['dpkg-deb','-f',str(package),'Version'],text=True).strip()==core_version for package in core_packages), 'Pinned cross-build core package missing from verified inputs'
 config.write_text("$crossbuild_core_depends = { powerpcspe => ['crossbuild-essential-powerpcspe:native (= "+core_version+")'] };\n1;\n")
 jobs_count=int(spec.get('build_jobs',8))
 assert 1<=jobs_count<=12, 'Reviewed per-package build jobs must be between 1 and 12'
 with config.open('a') as f:
  f.write("$build_environment = { 'OMP_NUM_THREADS' => '"+str(jobs_count)+"' };\n1;\n")
 if spec.get('qemu_cpu'):
  assert spec['qemu_cpu']=='e500v2', 'Unsupported target CPU override'
  with config.open('a') as f:
   f.write("$build_environment->{'QEMU_CPU'} = 'e500v2';\n1;\n")
 with config.open('a') as f:
  f.write("$unshare_tmpdir_template = '"+str(build_tmp)+"/tmp.sbuild.XXXXXXXXXX';\n1;\n")
 with config.open('a') as f:
  f.write("$apt_keep_downloaded_packages = 1;\n$clean_apt_cache = 0;\n$unshare_bind_mounts = [ { directory => '"+str(archive_cache)+"', mountpoint => '/var/cache/apt/archives' } ];\n1;\n")
 if shared_sdk:
  sdk_path=Path(shared_sdk['path'])
  assert sdk_path.resolve().is_relative_to((a.base.parent.parent/'tabor-shared-sdk').resolve())
  assert shared_sdk['mountpoint']=='/usr/lib/tabor-spe-toolchain'
  assert sha(a.base/shared_sdk['manifest'])==shared_sdk['manifest_sha256']
  require_read_only_sdk(sdk_path)
  mount_options=subprocess.check_output(['findmnt','--noheadings','--output','VFS-OPTIONS','--target',sdk_path],text=True).strip().split(',')
  assert 'ro' in mount_options, 'Shared compiler must be a read-only mount before a build starts'
  r['shared_sdk']=shared_sdk;save()
  with config.open('a') as f:
   f.write("push @{$unshare_bind_mounts}, { directory => '"+str(sdk_path)+"', mountpoint => '/usr/lib/tabor-spe-toolchain' };\n1;\n")
  # The SDK is already installed in the frozen dpkg status database, but apt's
  # resolver also needs its exact version in an enabled Packages index.
  sdk_repo=spec['shared_sdk_repository']
  repo_name=sdk_repo['directory']
  assert re.fullmatch(r'tabor-gcc14-repository-[0-9]{8}-[0-9]{3}',repo_name)
  repo=a.base.parent.parent/repo_name
  assert repo.is_dir() and not repo.is_symlink()
  sdk_deb=repo/('tabor-spe-toolchain_'+shared_sdk['version']+'_amd64.deb')
  assert sha(sdk_deb)==shared_sdk['package_sha256']==sdk_repo['package_sha256']
  index=repo/'Packages'
  assert sha(index)==sdk_repo['packages_sha256']
  with index.open() as stream:
   matches=[entry for entry in Packages.iter_paragraphs(stream,use_apt_pkg=False)
            if entry.get('Package')=='tabor-spe-toolchain' and entry.get('Version')==shared_sdk['version']
            and entry.get('Architecture')=='amd64' and entry.get('SHA256')==shared_sdk['package_sha256']]
  assert len(matches)==1 and Path(matches[0]['Filename']).name==sdk_deb.name
  r['shared_sdk_repository']={'directory':repo_name,'packages_sha256':sha(index),'package_sha256':sha(sdk_deb)};save()
  with config.open('a') as f:
   f.write("push @{$unshare_bind_mounts}, { directory => '"+str(repo)+"', mountpoint => '/srv/tabor-sdk-packages' };\n1;\n")
 if local_repository:
  with config.open('a') as f:
   f.write("push @{$unshare_bind_mounts}, { directory => '"+str(local_repository)+"', mountpoint => '/srv/tabor-extra-packages' };\n1;\n")
 if spec.get('configure_cache'):
  cache_spec=spec['configure_cache'];cache_path=a.project/cache_spec['path']
  assert sha(cache_path)==cache_spec['sha256']
  measured=json.loads(cache_path.read_text());values=measured['values']
  assert set(values)=={'xorg_cv_malloc0_returns_null'} and values['xorg_cv_malloc0_returns_null'] in ['yes','no']
  for evidence in cache_spec['evidence']:
   assert sha(a.project/evidence['path'])==evidence['sha256']
  r['configure_cache']=cache_spec;r['configure_cache_values']=values
  with config.open('a') as f:
   f.write("$build_environment->{'xorg_cv_malloc0_returns_null'} = '"+values['xorg_cv_malloc0_returns_null']+"';\n1;\n")
 owner=pwd.getpwnam('owner');os.chown(a.output,owner.pw_uid,owner.pw_gid)
 # CROSSBUILD_CORE_DEPENDS is a documented sbuild per-port extension. Every
 # entry names a real installed/package-managed tool or target development pkg.
 # --nolog also prevents sbuild mail; stdout is retained locally instead.
 build_profiles=spec.get('build_profiles','cross,nocheck')
 build_options='nocheck parallel='+str(jobs_count)
 if 'nodoc' in build_profiles.split(','):
  build_options+=' nodoc'
 cmd=['runuser','-u','owner','--','env','SBUILD_CONFIG='+str(config),
      'DEB_BUILD_OPTIONS='+build_options,'OMP_NUM_THREADS='+str(jobs_count),'sbuild','--chroot-mode=unshare','--chroot='+str(root_tar),
      '--build=amd64','--host='+spec.get('host_architecture','powerpcspe'),'--dist=trixie',
      '--profiles='+build_profiles,
      '--build-dep-resolver=apt','--no-apt-clean','--no-run-lintian','--nolog','--jobs='+str(jobs_count),
      '--build-dir='+str(a.output),str(dsc)]
 if spec.get('binary_nmu'):
  assert not spec.get('indep_only') and 0<int(spec['binary_nmu'])<1000
  cmd[-1:-1]=['--maintainer=Tabor SPE lab <root@localhost>', '--binNMU='+str(spec['binary_nmu']), '--make-binNMU=Rebuild for the SPE port at the frozen native library binary revision.']
 # Standard apt acquisition policy inside this disposable sbuild root.
 # Keep signed snapshot indexes and ordinary dependency/setup semantics.
 cmd[-1:-1]=["--chroot-setup-commands=echo 'Acquire::Retries \"5\";' > /etc/apt/apt.conf.d/80tabor-download-retries"]
 # Cross meson builds see gobject-introspection's QEMU-backed GIR tools (meson_gi_cross.py).
 if not spec.get('indep_only') and spec.get('host_architecture','powerpcspe')=='powerpcspe':
  cmd[-1:-1]=['--chroot-setup-commands='+meson_gi_cross_command()]
  r['meson_gi_cross_sha256']=sha(a.project/'scripts/meson_gi_cross.py')
 if spec.get('indep_only'):cmd[-1:-1]=['--arch-all','--no-arch-any']
 elif spec.get('binary_nmu') or spec.get('arch_only'):cmd[-1:-1]=['--no-arch-all']
 else:cmd[-1:-1]=['--arch-all','--arch-any']
 if local_repository:cmd[-1:-1]=['--extra-repository=deb [trusted=yes] file:/srv/tabor-extra-packages ./']
 if shared_sdk:cmd[-1:-1]=['--extra-repository=deb [trusted=yes] file:/srv/tabor-sdk-packages ./']
 for dependency in spec.get('extra_build_depends',[]):
  assert re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::(?:native|amd64))?',dependency)
  cmd[-1:-1]=['--add-depends='+dependency]
 if spec.get('build_input_checks'):
  cmd[-1:-1]=['--starting-build-commands='+starting_build_hook(spec['build_input_checks'])]
  r['build_input_checks']=spec['build_input_checks']
  r['build_input_gate_sha256']=sha(a.project/'scripts/build_input_gate.py')
 r['status']='sbuild-running';save()
 result=run(cmd,'sbuild',os.environ.copy())
 if result and spec.get('native_archive_recovery'):
  recovery=spec['native_archive_recovery'];audit=a.base/recovery['audit']
  proof=audit/'receipt.json';assert sha(proof)==recovery['receipt_sha256']
  audit_record=json.loads(proof.read_text())
  assert audit_record['base_lock_sha256']==sha(a.project/spec['base_lock'])
  assert sha(audit/'NativePackages')==audit_record['native_packages_sha256']
  requests=requests_for_failure(a.output/'sbuild.log',audit/'NativePackages',base_lock['repositories'])
  if requests:
   cache_output=a.output/'native-acquisition-recovery'
   code=run(['python3',a.project/'scripts/cache-frozen-native-archives.py','--audit',audit,
    '--lock',a.project/spec.get('native_archive_lock',spec['base_lock']),'--cache',cache_base/'pool','--output',cache_output,
    '--exact-file-cdn',*requests],'native-cache-recovery')
   assert code==0, 'Frozen native cache recovery integrity/provenance failure'
   recovered=json.loads((cache_output/'receipt.json').read_text())
   r['native_archive_recovery']={'requests':requests,'receipt_sha256':sha(cache_output/'receipt.json'),'status':recovered['status'],'retry_limit':1}
   if any(item['status'] in ['reused','cached-verified'] for item in recovered['items']):
    r['initial_sbuild_exit']=result
    (a.output/'sbuild.log').rename(a.output/'sbuild-initial.log')
    r['native_archive_recovery']['worker_cache_added']=refresh_apt_cache(cache_base,archive_cache)
    save()
    result=run(cmd,'sbuild',os.environ.copy())
 r['sbuild_exit']=result
 if result:raise RuntimeError('sbuild failed; retained standard dependency/build log')
 packages={f.name:{'sha256':sha(f),'bytes':f.stat().st_size} for f in a.output.glob('*.deb')}
 assert packages,'sbuild returned success without binary artifacts'
 r.update(status='debian-packages-built-not-target-installed',packages=packages)
 if spec.get('host_architecture','powerpcspe')=='amd64' and not spec.get('indep_only'):
  r['native_dependency_provider']=True
 r['installer_packages']={f.name:{'sha256':sha(f),'bytes':f.stat().st_size} for f in a.output.glob('*.udeb')}
 declared=Dsc(dsc.open()).get('Package-List','')
 produced=[subprocess.check_output(['dpkg-deb','-f',str(f),'Package'],text=True).strip() for pattern in ('*.deb','*.udeb') for f in a.output.glob(pattern)]
 def arch_matches(host,pattern):
  return subprocess.run(['dpkg-architecture','-a'+host,'-i'+pattern],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
 # Split builds account for their own half; admission pairs the Architecture: all half.
 scope='indep' if spec.get('indep_only') else 'arch' if spec.get('binary_nmu') or spec.get('arch_only') else 'full'
 r['package_set']=package_set(declared,produced,spec.get('host_architecture','powerpcspe'),arch_matches,scope,active_profiles=spec.get('build_profiles','cross,nocheck'))
 r['binary_output_mode']=('indep-only' if spec.get('indep_only') else 'arch-only-binnmu' if spec.get('binary_nmu')
                          else 'arch-only-split' if spec.get('arch_only') else 'arch-and-indep')
 r['omitted_binary_packages']=spec.get('omitted_binary_packages',[])
 r['build_metadata']={f.name:sha(f) for pattern in ['*.buildinfo','*.changes'] for f in a.output.glob(pattern)}
 save()
 inspection=['python3',a.project/'scripts/inspect-spe-package-payloads.py','--receipt',a.output/'receipt.json',
             '--output',a.output/'payload-inspection.json']
 if spec.get('host_architecture','powerpcspe')=='amd64' and not spec.get('indep_only'):
  inspection.append('--allow-native-amd64')
 assert run(inspection,'payload-inspection')==0
 r['payload_inspection_sha256']=sha(a.output/'payload-inspection.json')
except SourcePreparationComplete:
 pass
except Exception as error:
 r.update(status='failed',error=str(error));raise
finally:
 if 'archive_cache' in globals():
  r['apt_archive_cache'].update(retain_apt_cache(cache_base,archive_cache))
 save()
