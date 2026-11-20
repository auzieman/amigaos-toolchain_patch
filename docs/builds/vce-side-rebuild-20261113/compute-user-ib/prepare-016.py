from pathlib import Path
import subprocess,json,hashlib
base=Path('/srv/data1/tabor-build/linux-live-001/work');parent=base/'e2e-usb-20261113-015';w=base/'e2e-usb-20261113-016';inputs=Path('/home/owner/compute-le-side-20261113')
assert subprocess.check_output(['docker','inspect','--format','{{.State.Status}} {{.State.ExitCode}}','tabor-mesa-compute-le-20261113-001'],text=True).strip()=='exited 0'
r=json.loads((parent/'receipt.json').read_text());assert r['status']=='complete-kernel-modules-firmware-bundle-not-installed'
w.mkdir(exist_ok=False);inputs.mkdir(exist_ok=False)
for n in ['source','output']:subprocess.run(['cp','-a','--reflink=auto',str(parent/n),str(w/n)],check=True)
p=inputs/'0035.patch';p.write_text('--- a/drivers/gpu/drm/amd/amdgpu/amdgpu_cs.c\n+++ b/drivers/gpu/drm/amd/amdgpu/amdgpu_cs.c\n@@ -418,7 +418,8 @@\n \t/* This option changes the fetch contract, not the command values. */\n \tif (amdgpu_polaris11_le_user_ib &&\n \t    p->adev->asic_type == CHIP_POLARIS11 &&\n-\t    ring->funcs->type == AMDGPU_RING_TYPE_GFX)\n+\t    (ring->funcs->type == AMDGPU_RING_TYPE_GFX ||\n+\t     ring->funcs->type == AMDGPU_RING_TYPE_COMPUTE))\n \t\tib->is_le = true;\n #endif\n \treturn 0;\n--- a/drivers/gpu/drm/amd/amdgpu/amdgpu_drv.c\n+++ b/drivers/gpu/drm/amd/amdgpu/amdgpu_drv.c\n@@ -163,7 +163,7 @@\n-/* Diagnostic only: callers must explicitly submit LE GFX IB bytes. */\n+/* Diagnostic only: callers must explicitly submit LE GFX/COMPUTE IB bytes. */\n bool amdgpu_polaris11_le_user_ib;\n module_param_named(polaris11_le_user_ib, amdgpu_polaris11_le_user_ib, bool, 0444);\n-MODULE_PARM_DESC(polaris11_le_user_ib, "Polaris11 BE diagnostic: fetch explicit LE userspace GFX IBs without legacy hardware swapping (default off)");\n+MODULE_PARM_DESC(polaris11_le_user_ib, "Polaris11 BE diagnostic: fetch explicit LE userspace GFX/COMPUTE IBs without legacy hardware swapping (default off)");\n int amdgpu_exp_hw_support;\n int amdgpu_dc = -1;\n int amdgpu_sched_jobs = 32;\n')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rels=['drivers/gpu/drm/amd/amdgpu/amdgpu_cs.c','drivers/gpu/drm/amd/amdgpu/amdgpu_drv.c'];before={n:sha(w/'source'/n) for n in rels}
subprocess.run(['git','apply','--check',str(p)],cwd=w/'source',check=True);subprocess.run(['git','apply',str(p)],cwd=w/'source',check=True)
(w/'boundary-stage.json').write_text(json.dumps({'parent_candidate':parent.name,'patch_sha256':sha(p),'inputs':before,'outputs':{n:sha(w/'source'/n) for n in rels},'requires_paired_mesa_compute_le':True,'hardware_tested':False},indent=2)+'\n')
s=Path('/home/owner/vce-side-20261113/build.py').read_text();older=json.loads((base/'e2e-usb-20261109-014/receipt.json').read_text())
s=s.replace('e2e-usb-20261109-014','e2e-usb-20261113-015').replace("release='6.12.113-tabor-e2e-015'","release='6.12.113-tabor-e2e-016'")
s=s.replace("original.replace('CONFIG_LOCALVERSION=\"-tabor-e2e-014\"','CONFIG_LOCALVERSION=\"-tabor-e2e-015\"')","original.replace('CONFIG_LOCALVERSION=\"-tabor-e2e-015\"','CONFIG_LOCALVERSION=\"-tabor-e2e-016\"')")
s=s.replace(older['module_verification']['module_sha256'],r['module_verification']['module_sha256']).replace(older['config_sha256'],r['config_sha256'])
assert "original.replace('CONFIG_LOCALVERSION=\"-tabor-e2e-015\"','CONFIG_LOCALVERSION=\"-tabor-e2e-016\"')" in s
(inputs/'build.py').write_text(s)
argv=json.loads((parent/'launch.json').read_text())['argv'];argv=[v.replace('e2e-usb-20261113-015','e2e-usb-20261113-016').replace('tabor-e2e-usb-build-015','tabor-e2e-usb-build-016').replace('/home/owner/vce-side-20261113','/home/owner/compute-le-side-20261113') for v in argv]
p=subprocess.run(argv,capture_output=True,text=True);(w/'launch.json').write_text(json.dumps({'argv':argv,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr},indent=2)+'\n');print(p.stdout,p.stderr);assert p.returncode==0
