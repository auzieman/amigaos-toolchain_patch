from pathlib import Path
import subprocess,json,hashlib,shutil,os,re,tarfile
b=Path('/srv/data1/tabor-build/linux-live-001/work');w=b/'mesa-native-constants-20261113-001';d=w/'qualification-002';d.mkdir(exist_ok=False)
receipt={'status':'waiting-for-build','gpu_execution_tested':False,'board_deployed':False}
def save(): (d/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
save()
try:
 r=subprocess.run(['docker','wait','tabor-mesa-native-constants-20261113-001'],capture_output=True,text=True,check=True)
 assert r.stdout.strip()=='0', 'build container failed: '+r.stdout
 assert (w/'build.exit').read_text().strip()=='0'
 assert json.loads((w/'receipt.json').read_text())['target_gcc'].startswith('14.')
 receipt['status']='assembling-runtime';save()
 root=d/'root';shutil.copytree('/home/owner/cube-corrected-live-20261113-001/root',root,symlinks=True)
 for p in (w/'output/usr/lib').rglob('*'):
  if (p.is_file() or p.is_symlink()) and '.so' in p.name:
   q=root/'usr/lib'/p.relative_to(w/'output/usr/lib');q.parent.mkdir(parents=True,exist_ok=True)
   if q.exists() or q.is_symlink():q.unlink()
   if p.is_symlink():
    assert not p.readlink().is_absolute();q.symlink_to(p.readlink())
   else:shutil.copy2(p,q)
 # Replace historical compiler runtimes with validated GCC14 provider payloads.
 runtimes=b/'gcc14-runtime-package-20261113-004';rr=json.loads((runtimes/'receipt.json').read_text());ex=d/'gcc14-runtimes';ex.mkdir()
 for name,meta in rr['packages'].items():
  if '-dev_' in name:continue
  pkg=runtimes/name;assert hashlib.sha256(pkg.read_bytes()).hexdigest()==meta['sha256']
  subprocess.run(['dpkg-deb','-x',str(pkg),str(ex)],check=True)
 for name,expected in rr['input_libraries'].items():
  if name.endswith('.a'):continue
  candidates=[p for p in ex.rglob(name) if p.is_file() and not p.is_symlink()]
  assert len(candidates)==1,(name,candidates)
  p=candidates[0];assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
  q=root/'lib'/name
  if q.exists() or q.is_symlink():q.unlink()
  shutil.copy2(p,q)
  # Root's /lib appears first in loader search; replace SONAME links there.
  soname='libstdc++.so.6' if name.startswith('libstdc++') else ('libatomic.so.1' if name.startswith('libatomic') else name)
  if soname!=name:
   link=root/'lib'/soname
   if link.exists() or link.is_symlink():link.unlink()
   link.symlink_to(name)
 shim=root/'usr/lib/libamdgpu_noop_drm_shim.so';assert shim.is_file()
 # Existing time64 adapter remains outside runtime; only used under QEMU.
 qemu='/usr/bin/qemu-ppc'
 def invoke(name,fixture):
  cap=d/(name+'-captures');cap.mkdir()
  env={'LD_PRELOAD':str(b/'native-vertex-contract-20261109-001/offline-stat-compat.so')+':'+str(shim),'AMDGPU_GPU_ID':'polaris12','DRM_SHIM_DEBUG':'1','MESA_LOADER_DRIVER_OVERRIDE':'radeonsi','GALLIUM_DRIVER':'radeonsi','PIGLIT_PLATFORM':'surfaceless_egl','EGL_PLATFORM':'surfaceless','MESA_SHADER_CACHE_DISABLE':'true','TABOR_SHADER_CAPTURE_DIR':str(cap),'TABOR_IB_CAPTURE_DIR':str(cap),'TABOR_NATIVE_VERTEX_DATA':'true','AMD_DEBUG':'ps'}
  cmd=[qemu,'-cpu','e500v2','-L',str(root)]
  for k,v in env.items():cmd+=['-E',k+'='+v]
  cmd += [str(root/'lib/ld.so.1'),'--library-path',str(root/'lib')+':'+str(root/'usr/lib'),str(root/'usr/bin/shader_runner_gles2'),str(fixture),'-auto','-fbo']
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=60);text=r.stdout+r.stderr;(d/(name+'.log')).write_text(text)
  errors=[x for x in text.splitlines() if re.search(r'ACO ERROR|LLVM ERROR|NIR validation failed|never defined|Unimplemented NIR|Assertion .* failed|qemu: uncaught',x)]
  evidence=bool(list(cap.glob('upload-*.bin')))
  result={'exit':r.returncode,'compiler_errors':errors,'shader_uploads_captured':evidence,'gpu_execution_tested':False}
  expected_noop = (name=='rgb' and r.returncode==1 and
   text.count('Probe color at (0,0)')==3 and
   text.count('Observed: 0.000000 0.000000 0.000000 0.000000')==3 and
   re.findall(r'Test failure on line (\d+)',text)==['33','37','41'] and
   all(text.count('Expected: '+color)==1 for color in ['1.000000 0.000000 0.000000 1.000000','0.000000 1.000000 0.000000 1.000000','0.000000 0.000000 1.000000 1.000000']) and
   'PIGLIT: {"result": "fail" }' in text)
  result['expected_noop_pixel_failure']=expected_noop
  result['compiler_gate_passed']=not errors and evidence and (r.returncode==0 or expected_noop)
  assert result['compiler_gate_passed'],result
  return result
 receipt['status']='running-offline-compiler-gates';save()
 receipt['cube']=invoke('cube',b/'cube-shader-review-20261113-002/cube.shader_test')
 receipt['rgb']=invoke('rgb',root/'tests/sanity.shader_test')
 receipt['native_constant_array']=invoke('native-constant-array',w/'native-constant-array.shader_test')
 # Remove no-op shim after tests; it must never reach the physical runtime.
 for p in root.rglob('*shim*'):
  if p.is_file() or p.is_symlink():p.unlink()
 assert not list(root.rglob('*shim*'));assert not list(root.rglob('*stat-compat*'))
 for binary in ['kmscube','shader_runner_gles2']:
  cmd=[qemu,'-cpu','e500v2','-L',str(root),str(root/'lib/ld.so.1'),'--library-path',str(root/'lib')+':'+str(root/'usr/lib'),'--list',str(root/'usr/bin'/binary)]
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=20);(d/(binary+'-loader.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
 receipt['files']={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and not p.is_symlink()}
 receipt['source_sha256']={n:hashlib.sha256((w/'mesa-source'/n).read_bytes()).hexdigest() for n in ['src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp','src/amd/common/ac_debug.c','src/gallium/drivers/radeonsi/si_nir_lower_vs_inputs.c']}
 with tarfile.open(d/'runtime.tar','w') as t:
  for p in root.iterdir():t.add(p,arcname=p.name)
 receipt['tar_sha256']=hashlib.sha256((d/'runtime.tar').read_bytes()).hexdigest()
 receipt['status']='offline-qualified-runtime-not-deployed';receipt['target_gcc']='14.2.0';receipt['compiler_runtimes']='14.2.0+spe1';save()
except BaseException as e:
 receipt['status']='failed';receipt['error']=str(e);save();raise
