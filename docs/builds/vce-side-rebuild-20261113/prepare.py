from pathlib import Path
import json,subprocess,hashlib
base=Path('/srv/data1/tabor-build/linux-live-001/work')
parent=base/'e2e-usb-20261109-014';w=base/'e2e-usb-20261113-015'
inputs=Path('/home/owner/vce-side-20261113');inputs.mkdir(exist_ok=True)
patch='--- a/drivers/gpu/drm/amd/amdgpu/amdgpu_ring.c\n+++ b/drivers/gpu/drm/amd/amdgpu/amdgpu_ring.c\n@@ -763,7 +763,8 @@\n \t       (ring->funcs->type == AMDGPU_RING_TYPE_GFX ||\n \t\tring->funcs->type == AMDGPU_RING_TYPE_KIQ ||\n \t\tring->funcs->type == AMDGPU_RING_TYPE_COMPUTE ||\n-\t\tring->funcs->type == AMDGPU_RING_TYPE_UVD_ENC);\n+\t\tring->funcs->type == AMDGPU_RING_TYPE_UVD_ENC ||\n+\t\tring->funcs->type == AMDGPU_RING_TYPE_VCE);\n #else\n \treturn false;\n #endif\n--- a/drivers/gpu/drm/amd/amdgpu/amdgpu_vce.c\n+++ b/drivers/gpu/drm/amd/amdgpu/amdgpu_vce.c\n@@ -426,6 +426,21 @@\n \t}\n }\n \n+/*\n+ * Polaris11 big-endian: VCE fetches its ring and IB memory little-endian\n+ * (VCE_LMI_SWAP_CNTL/1 stay 0), so kernel-built VCE messages are stored LE,\n+ * matching the ring words written through amdgpu_ring_write().\n+ */\n+static void amdgpu_vce_encode_ib(struct amdgpu_ring *ring, struct amdgpu_ib *ib)\n+{\n+\tunsigned int i;\n+\n+\tif (!amdgpu_ring_uses_sw_le(ring))\n+\t\treturn;\n+\tfor (i = 0; i < ib->length_dw; i++)\n+\t\tib->ptr[i] = (__force u32)cpu_to_le32(ib->ptr[i]);\n+}\n+\n /**\n  * amdgpu_vce_get_create_msg - generate a VCE create msg\n  *\n@@ -499,6 +514,7 @@\n \tib->ptr[ib->length_dw++] = addr;\n \tib->ptr[ib->length_dw++] = 0x00000001;\n \n+\tamdgpu_vce_encode_ib(ring, ib);\n \tfor (i = ib->length_dw; i < ib_size_dw; ++i)\n \t\tib->ptr[i] = 0x0;\n \n@@ -565,6 +581,7 @@\n \tib->ptr[ib->length_dw++] = 0x00000008; /* len */\n \tib->ptr[ib->length_dw++] = 0x02000001; /* destroy cmd */\n \n+\tamdgpu_vce_encode_ib(ring, ib);\n \tfor (i = ib->length_dw; i < ib_size_dw; ++i)\n \t\tib->ptr[i] = 0x0;\n \n'
assert hashlib.sha256(patch.encode()).hexdigest()=='48c83f99015029a0346685e57e13098983d8fb65d9c5928dc1691d241d75302b'
r=json.loads((parent/'receipt.json').read_text());assert r['status']=='complete-kernel-modules-firmware-bundle-not-installed'
w.mkdir(exist_ok=False)
for name in ('source','output'):subprocess.run(['cp','-a','--reflink=auto',str(parent/name),str(w/name)],check=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rels=['drivers/gpu/drm/amd/amdgpu/amdgpu_ring.c','drivers/gpu/drm/amd/amdgpu/amdgpu_vce.c']
before={rel:sha(w/'source'/rel) for rel in rels}
(inputs/'0034.patch').write_text(patch)
subprocess.run(['git','apply','--check',str(inputs/'0034.patch')],cwd=w/'source',check=True)
subprocess.run(['git','apply',str(inputs/'0034.patch')],cwd=w/'source',check=True)
(w/'boundary-stage.json').write_text(json.dumps({'parent_candidate':parent.name,'contributor_commit':'ac85909','patch_sha256':sha(inputs/'0034.patch'),'inputs':before,'outputs':{rel:sha(w/'source'/rel) for rel in rels},'hardware_tested':False},indent=2)+'\n')
s=Path('/home/owner/envelope-trace-20261109/build.py').read_text()
old=json.loads((base/'e2e-usb-20261109-013/receipt.json').read_text())
s=s.replace('e2e-usb-20261109-013','e2e-usb-20261109-014').replace("release='6.12.113-tabor-e2e-014'","release='6.12.113-tabor-e2e-015'")
s=s.replace("original.replace('CONFIG_LOCALVERSION=\"-tabor-e2e-013\"','CONFIG_LOCALVERSION=\"-tabor-e2e-014\"')","original.replace('CONFIG_LOCALVERSION=\"-tabor-e2e-014\"','CONFIG_LOCALVERSION=\"-tabor-e2e-015\"')")
s=s.replace(old['module_verification']['module_sha256'],r['module_verification']['module_sha256']).replace(old['config_sha256'],r['config_sha256'])
(inputs/'build.py').write_text(s)
cmd=json.loads((parent/'launch.json').read_text())['argv']
cmd=[x.replace('e2e-usb-20261109-014','e2e-usb-20261113-015').replace('tabor-e2e-usb-build-014','tabor-e2e-usb-build-015').replace('/home/owner/envelope-trace-20261109','/home/owner/vce-side-20261113') for x in cmd]
p=subprocess.run(cmd,capture_output=True,text=True)
(w/'launch.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr},indent=2)+'\n')
print(p.stdout,p.stderr);assert p.returncode==0
