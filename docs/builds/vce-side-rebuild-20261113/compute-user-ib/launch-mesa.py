import subprocess,json,pathlib,hashlib
base=pathlib.Path('/srv/data1/tabor-build/linux-live-001/work')
parent=base/'mesa-shader-payload-20261113-001';dest=base/'mesa-compute-le-20261113-001'
assert not dest.exists()
print(pathlib.Path('/proc/meminfo').read_text().splitlines()[2]);print(subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True))
dest.mkdir()
for name in ['mesa-source','build','spe-cross.ini']:
 subprocess.run(['cp','-a','--reflink=auto',str(parent/name),str(dest/name)],check=True)
patches={'mesa-compute-user-ib-software-le.patch': '--- a/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp\n+++ b/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp\n@@ -28,12 +28,13 @@\n \n /* Opt-in diagnostic paired with kernel polaris11_le_user_ib=1.\n  * Keep CPU construction and chain-size fixups native until publication.\n- * This does not touch descriptors, shader binaries, or other engines.\n+ * Applies to GFX and auxiliary COMPUTE IBs. Referenced payloads keep their own layouts.\n  */\n static bool tabor_explicit_le_gfx_ib(struct amdgpu_winsys *aws, enum amd_ip_type ip)\n {\n #if UTIL_ARCH_BIG_ENDIAN\n-   return ip == AMD_IP_GFX && aws->info.family == CHIP_POLARIS11 &&\n+   return (ip == AMD_IP_GFX || ip == AMD_IP_COMPUTE) &&\n+          aws->info.family == CHIP_POLARIS11 &&\n           debug_get_bool_option("TABOR_POLARIS11_LE_IB", false);\n #else\n    return false;\n@@ -2225,11 +2226,12 @@\n        * each completed chunk once, including links patched by set_ib_size.\n        * Kernel chunk metadata remains native; only GPU IB memory is LE.\n        */\n-      const char *capture_dir = cs->ip_type == AMD_IP_GFX ? getenv("TABOR_IB_CAPTURE_DIR") : NULL;\n+      const char *capture_dir = (cs->ip_type == AMD_IP_GFX || cs->ip_type == AMD_IP_COMPUTE) ? getenv("TABOR_IB_CAPTURE_DIR") : NULL;\n       static unsigned capture_serial;\n       unsigned capture_id = 0;\n       if (capture_dir) {\n          capture_id = p_atomic_inc_return(&capture_serial);\n+         fprintf(stderr, "TABOR_IB_CAPTURE submit=%u ip=%u\\n", capture_id, (unsigned)cs->ip_type);\n          for (unsigned i = 0; i < rcs->num_prev; i++)\n             tabor_capture_ib(capture_dir, capture_id, i, "canonical", rcs->prev[i].buf,\n                              rcs->prev[i].cdw, true);\n'}
for name,body in patches.items():
 p=dest/name;p.write_text(body)
 subprocess.run(['git','apply','--check',str(p)],cwd=dest/'mesa-source',check=True)
 subprocess.run(['git','apply',str(p)],cwd=dest/'mesa-source',check=True)
r=json.loads((parent/'receipt.json').read_text());argv=r['argv']
argv=[x.replace(str(parent),str(dest)).replace('tabor-mesa-shader-payload-20261113-001','tabor-mesa-compute-le-20261113-001') for x in argv]
argv[-1]='set -eu\nw=/work/radeonsi-aco-20261109-001\ntrap \'r=$?; echo "$r" > "$w/build.exit"\' EXIT\nninja -C "$w/build" -j2 > "$w/build.log" 2>&1\nDESTDIR="$w/output" ninja -C "$w/build" install > "$w/install.log" 2>&1\n'
p=subprocess.run(argv,capture_output=True,text=True);print(p.stdout,p.stderr)
r={'parent':str(parent),'target_gcc':r['target_gcc'],'patches':{n:hashlib.sha256(s.encode()).hexdigest() for n,s in patches.items()},'argv':argv,'status':'building' if p.returncode==0 else 'launch-failed','diagnostic_only':True,'render_fix_claimed':False}
(dest/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');assert p.returncode==0
