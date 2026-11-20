from pathlib import Path
import runpy,subprocess,os,signal,time,json
w=Path(__file__).resolve().parent;d=w/'cube-015-001';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249']
r='/opt/tabor-native-vertex-20261109'
env='TABOR_REQUIRE_HARDWARE=1 TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_DRIVER=radeonsi MESA_LOADER_DRIVER_OVERRIDE=radeonsi LIBGL_DRIVERS_PATH='+r+'/usr/lib/dri '
cmd=env+r+'/lib/ld.so.1 --library-path '+r+'/lib:'+r+'/usr/lib /opt/tabor-radeonsi-20261109/usr/bin/kmscube -D /dev/dri/card0 -m 0 -c 120'
with (d/'kmsg.txt').open('wb') as f:
 log=subprocess.Popen(ssh+['cat /dev/kmsg'],stdout=f,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  subprocess.run(ssh+['echo TABOR_CUBE_015_BEGIN > /dev/kmsg'],check=True,timeout=10);time.sleep(.5)
  assert b'TABOR_CUBE_015_BEGIN' in (d/'kmsg.txt').read_bytes()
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
