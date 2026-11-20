from pathlib import Path
import runpy,subprocess,os,signal,time,json
w=Path(__file__).resolve().parent;d=w/'cube-016-visible-001';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249']
r='/opt/tabor-compute-le-20261113'
env='TABOR_REQUIRE_HARDWARE=1 TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_DRIVER=radeonsi MESA_LOADER_DRIVER_OVERRIDE=radeonsi GBM_BACKENDS_PATH='+r+'/usr/lib/gbm '
cmd=env+r+'/lib/ld.so.1 --library-path '+r+'/lib:'+r+'/usr/lib '+r+'/usr/bin/kmscube -D /dev/dri/card0 -v 1280x720-60 -m 0 -c 600'
with (d/'kmsg.txt').open('wb') as f:
 log=subprocess.Popen(ssh+['cat /dev/kmsg'],stdout=f,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  subprocess.run(ssh+['echo TABOR_CUBE_016_VISIBLE_BEGIN > /dev/kmsg'],check=True,timeout=10);time.sleep(.5)
  assert b'TABOR_CUBE_016_VISIBLE_BEGIN' in (d/'kmsg.txt').read_bytes()
  try:
   p=subprocess.run(ssh+[cmd],capture_output=True,timeout=35)
   result={'exit':p.returncode,'timeout':False,'command':cmd};out=p.stdout+p.stderr
  except subprocess.TimeoutExpired as e:
   result={'exit':None,'timeout':True,'command':cmd};out=(e.stdout or b'')+(e.stderr or b'')
  (d/'cube.txt').write_bytes(out);(d/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(result);print(out.decode(errors='replace')[-5000:])
  p=subprocess.run(ssh+['cat /proc/sys/kernel/tainted; cat /proc/fb; cat /sys/kernel/debug/dri/0/amdgpu_fence_info; dmesg'],capture_output=True,timeout=15)
  (d/'after.txt').write_bytes(p.stdout+p.stderr);print('Post-test SSH:',p.returncode)
 finally:
  os.killpg(log.pid,signal.SIGTERM);log.wait(timeout=5)
