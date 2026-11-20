from pathlib import Path
import runpy,subprocess,os,signal,time,json
w=Path(__file__).resolve().parent;d=w/'cube-016-debug-visible-002';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249']
r='/opt/tabor-const-upload-20261113'
env='PATH=/run/cube-vm-tools:/bin:/sbin AMD_DEBUG=vs,ps,check_vm TABOR_SHADER_CAPTURE_DIR=/run/cube-016-debug-visible-002 TABOR_REQUIRE_HARDWARE=1 TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_DRIVER=radeonsi MESA_LOADER_DRIVER_OVERRIDE=radeonsi GBM_BACKENDS_PATH='+r+'/usr/lib/gbm '
cmd=env+r+'/lib/ld.so.1 --library-path '+r+'/lib:'+r+'/usr/lib '+r+'/usr/bin/kmscube -D /dev/dri/card0 -v 1280x720-60 -m 0 -c 1800'
# Verify paired live kernel/runtime and stop if an earlier GPU fault exists.
import hashlib
receipt=json.loads((w/'const-upload-runtime/runtime-receipt.json').read_text())
p=subprocess.run(ssh+['uname -r; cat /proc/sys/kernel/tainted; cat /sys/module/amdgpu/parameters/polaris11_le_user_ib; /sbin/busybox-modules sha256sum '+r+'/usr/lib/libgallium-25.0.7.so; dmesg'],capture_output=True,text=True,timeout=15)
(d/'before.txt').write_text(p.stdout+p.stderr)
assert p.returncode==0
lines=p.stdout.splitlines();assert lines[:3]==['6.12.113-tabor-e2e-016','0','Y']
assert lines[3].split()[0]==receipt['files']['usr/lib/libgallium-25.0.7.so']
assert not any(x in p.stdout.lower() for x in ['gpu reset','ring gfx timeout','vm fault ('])
subprocess.run(ssh+['mkdir /run/cube-016-debug-visible-002'],check=True,timeout=10)
with (d/'kmsg.txt').open('wb') as f:
 log=subprocess.Popen(ssh+['cat /dev/kmsg'],stdout=f,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  subprocess.run(ssh+['echo TABOR_CUBE_016_DEBUG_VISIBLE_002 > /dev/kmsg'],check=True,timeout=10);time.sleep(.5)
  assert b'TABOR_CUBE_016_DEBUG_VISIBLE_002' in (d/'kmsg.txt').read_bytes()
  results=[]
  for mode in ['1280x720-60']:
   modecmd=cmd.replace('1280x720-60',mode)
   with (d/(mode+'.txt')).open('wb') as output:
    proc=subprocess.Popen(ssh+[modecmd],stdin=subprocess.PIPE,stdout=output,stderr=subprocess.STDOUT)
    try:
     rc=proc.wait(timeout=55)
    except subprocess.TimeoutExpired:
     proc.terminate();rc=proc.wait(timeout=5)
    finally:
     proc.stdin.close()
   check=subprocess.run(ssh+['dmesg; cat /sys/kernel/debug/dri/0/amdgpu_fence_info'],capture_output=True,timeout=15)
   (d/(mode+'-after.txt')).write_bytes(check.stdout+check.stderr)
   text=(d/(mode+'.txt')).read_text(errors='replace')
   results.append({'mode':mode,'exit':rc,'early_interruption':'user interrupted' in text})
   print(results[-1],flush=True)
   print(text[-1800:],flush=True)
   recent=check.stdout.split(b'TABOR_CUBE_016_DEBUG_VISIBLE_002')[-1]
   if check.returncode or any(x in recent.lower() for x in [b'gpu reset',b'ring gfx timeout',b'vm fault']):
    print('Stopping mode cycle: fault or SSH failure',flush=True);break
   time.sleep(2)
  captures=d/'shader-captures';captures.mkdir()
  names=subprocess.check_output(ssh+['ls /run/cube-016-debug-visible-002'],text=True,timeout=10).splitlines()
  for name in names:
   assert '/' not in name and name not in ['.','..']
   p=subprocess.run(ssh+['cat /run/cube-016-debug-visible-002/'+name],capture_output=True,timeout=15)
   if p.returncode==0:(captures/name).write_bytes(p.stdout)
  (d/'result.json').write_text(json.dumps(results,indent=2)+'\n')
  p=subprocess.run(ssh+['cat /proc/sys/kernel/tainted; cat /proc/fb; cat /sys/kernel/debug/dri/0/amdgpu_fence_info; dmesg'],capture_output=True,timeout=15)
  (d/'after.txt').write_bytes(p.stdout+p.stderr);print('Post-test SSH:',p.returncode)
 finally:
  os.killpg(log.pid,signal.SIGTERM);log.wait(timeout=5)
