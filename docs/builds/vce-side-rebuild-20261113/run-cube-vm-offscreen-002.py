from pathlib import Path
import runpy,subprocess,json,os,signal,time
w=Path(__file__).resolve().parent;d=w/'cube-vm-offscreen-002';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249'];root='/opt/tabor-cube-corrected-20261113'
def get(c,timeout=15):
 p=subprocess.run(ssh+[c],capture_output=True,text=True,timeout=timeout);assert p.returncode==0,p.stderr;return p.stdout
pre=get('uname -r; cat /proc/sys/kernel/tainted; cat /sys/module/amdgpu/parameters/polaris11_le_user_ib; cat /proc/sys/kernel/random/boot_id; cat /proc/mounts; dmesg');(d/'before.txt').write_text(pre)
assert pre.splitlines()[:3]==['6.12.113-tabor-e2e-015','0','Y']
assert not any(x in pre.lower() for x in ['gpu reset','ring gfx timeout','vm fault ('])
assert get('/sbin/busybox-modules sha256sum '+root+'/usr/lib/libgallium-25.0.7.so').split()[0]=='78f4848b2b583b35a73e01b4591bba21ee66cda8057e7773fe38b8efd2110343'
subprocess.run(ssh+['mkdir -p /run/cube-vm-tools; cat > /run/cube-vm-tools/dmesg; chmod 755 /run/cube-vm-tools/dmesg; echo Y > /sys/module/printk/parameters/time'],input=(w/'rescue-dmesg-for-mesa.sh').read_bytes(),check=True,timeout=10)
normalized=get('PATH=/run/cube-vm-tools:/bin:/sbin dmesg')
import re
assert normalized and all(re.match(r'^\[\s*\d+\.\d+\]',line) for line in normalized.splitlines() if line)
subprocess.run(ssh+['mkdir -p /run/cube-vm-002; cat > /run/cube-vm-002/cube.shader_test'],input=(w/'cube-offline-review/cube.shader_test').read_bytes(),check=True,timeout=10)
cmd='PATH=/run/cube-vm-tools:/bin:/sbin HOME=/run/cube-vm-002 AMD_DEBUG=check_vm,ib,vs,ps PIGLIT_PLATFORM=surfaceless_egl EGL_PLATFORM=surfaceless TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 TABOR_IB_CAPTURE_DIR=/run/cube-vm-002 TABOR_SHADER_CAPTURE_DIR=/run/cube-vm-002 MESA_SHADER_CACHE_DISABLE=true GALLIUM_DRIVER=radeonsi MESA_LOADER_DRIVER_OVERRIDE=radeonsi '+root+'/lib/ld.so.1 --library-path '+root+'/lib:'+root+'/usr/lib '+root+'/usr/bin/shader_runner_gles2 /run/cube-vm-002/cube.shader_test -auto -fbo'
with (d/'kmsg.txt').open('wb') as f:
 logger=subprocess.Popen(ssh+['cat /dev/kmsg'],stdout=f,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  get('echo TABOR_CUBE_VM_OFFSCREEN_BEGIN > /dev/kmsg');time.sleep(.3)
  assert b'TABOR_CUBE_VM_OFFSCREEN_BEGIN' in (d/'kmsg.txt').read_bytes()
  try:
   p=subprocess.run(ssh+[cmd],capture_output=True,timeout=25);result={'exit':p.returncode,'controller_timeout':False};out=p.stdout+p.stderr
  except subprocess.TimeoutExpired as e:result={'exit':None,'controller_timeout':True};out=(e.stdout or b'')+(e.stderr or b'')
  result['command']=cmd;(d/'output.txt').write_bytes(out);print(out.decode(errors='replace')[-3500:],flush=True)
  p=subprocess.run(ssh+['cat /proc/sys/kernel/tainted; cat /proc/fb; cat /proc/sys/kernel/random/boot_id; dmesg'],capture_output=True,timeout=15);(d/'after.txt').write_bytes(p.stdout+p.stderr)
  p=subprocess.run(ssh+['/sbin/busybox-modules tar -cf - -C /run cube-vm-001'],capture_output=True,timeout=20);(d/'captures.tar').write_bytes(p.stdout)
  kernel=(d/'kmsg.txt').read_text(errors='replace').split('TABOR_CUBE_VM_OFFSCREEN_BEGIN')[-1]
  result['gpu_fault_observed']=any(x in kernel.lower() for x in ['vm fault','gpu fault','ring gfx timeout','gpu reset'])
  result['passed']=result['exit']==0 and not result['gpu_fault_observed'] and b'"result": "pass"' in out and b'ACO ERROR' not in out
  (d/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
 finally:
  os.killpg(logger.pid,signal.SIGTERM);logger.wait(timeout=5)
