from pathlib import Path
import shutil,hashlib,json,subprocess,tarfile
base=Path('/srv/data1/tabor-build/linux-live-001/work');src=base/'f2f-contract-20261109-001';d=Path('/home/owner/cube-corrected-live-20261113-001');d.mkdir(exist_ok=False)
root=d/'root';shutil.copytree('/home/owner/native-vertex-live-20261109-001/root',root,symlinks=True)
for p in (src/'offline-spe-output/usr/lib').rglob('*'):
 if (p.is_file() or p.is_symlink()) and '.so' in p.name and 'shim' not in p.name:
  q=root/'usr/lib'/p.relative_to(src/'offline-spe-output/usr/lib');q.parent.mkdir(parents=True,exist_ok=True)
  if q.exists() or q.is_symlink():q.unlink()
  if p.is_symlink():
   assert not p.readlink().is_absolute();q.symlink_to(p.readlink())
  else:shutil.copy2(p,q)
shutil.copy2(base/'kmscube-build-20261109-001/output/usr/bin/kmscube',root/'usr/bin/kmscube')
assert not list(root.rglob('*shim*'));assert not list(root.rglob('*stat-compat*'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(root/'usr/lib/libgallium-25.0.7.so')=='78f4848b2b583b35a73e01b4591bba21ee66cda8057e7773fe38b8efd2110343'
files={str(p.relative_to(root)):sha(p) for p in root.rglob('*') if p.is_file() and not p.is_symlink()}
receipt={'status':'assembled-not-deployed','files':files,'purpose':'isolated historical diagnostic runtime, not GCC14 distribution acceptance','source_fix':'0014-preserve-provisional-vertex-format-contract.patch','hardware_render_tested':False,'compiler_gate':'cube fixture passed; final shader uploads unchanged','excluded':['no-op shims','stat adapter']}
(d/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with tarfile.open(d/'runtime.tar','w') as t:
 for p in root.iterdir():t.add(p,arcname=p.name)
for binary in ['kmscube','shader_runner_gles2']:
 r=subprocess.run(['qemu-ppc','-cpu','e500v2','-L',str(root),str(root/'lib/ld.so.1'),'--library-path',str(root/'lib')+':'+str(root/'usr/lib'),'--list',str(root/'usr/bin'/binary)],capture_output=True,text=True,timeout=20)
 (d/(binary+'-loader.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
print('Runtime assembled; shims excluded; both loader dependency checks pass. Files:',len(files))
