from pathlib import Path
import runpy,subprocess,json,os,signal,time
w=Path(__file__).resolve().parent;d=w/'constant-fragment-array-001';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249'];root='/opt/tabor-array-color-20261113'
def get(c,timeout=15):
 p=subprocess.run(ssh+[c],capture_output=True,text=True,timeout=timeout);assert p.returncode==0,p.stderr;return p.stdout
pre=get('uname -r; cat /proc/sys/kernel/tainted; cat /sys/module/amdgpu/parameters/polaris11_le_user_ib; cat /proc/sys/kernel/random/boot_id; cat /proc/mounts; dmesg');(d/'before.txt').write_text(pre)
assert pre.splitlines()[:3]==['6.12.113-tabor-e2e-016','0','Y']
assert pre.splitlines()[3] not in ['a7c421ac-e811-402d-a35c-5b3e07255cbf','ea5049c9-d05e-440d-be03-55cd7e00044d','03cb8618-f9b8-4ab4-9036-586e832a6763'], 'Fresh boot required; refuse known failed boot'
runtime=json.loads((w/'array-color-runtime/runtime-receipt.json').read_text())
assert runtime['status']=='offline-qualified-runtime-not-deployed' and runtime['target_gcc'].startswith('14.')
expected=runtime['files']['usr/lib/libgallium-25.0.7.so']
assert not any(x in pre.lower() for x in ['gpu reset','ring gfx timeout','vm fault ('])
assert get('/sbin/busybox-modules sha256sum '+root+'/usr/lib/libgallium-25.0.7.so').split()[0]==expected
subprocess.run(ssh+['mkdir -p /run/cube-vm-tools; cat > /run/cube-vm-tools/dmesg; chmod 755 /run/cube-vm-tools/dmesg; echo Y > /sys/module/printk/parameters/time'],input=(w/'rescue-dmesg-for-mesa.sh').read_bytes(),check=True,timeout=10)
normalized=get('PATH=/run/cube-vm-tools:/bin:/sbin dmesg')
import re
assert normalized and all(re.match(r'^\[\s*\d+\.\d+\]',line) for line in normalized.splitlines() if line)
subprocess.run(ssh+['mkdir -p /run/constant-fragment-array-001; cat > /run/constant-fragment-array-001/cube.shader_test'],input=(w/'constant-fragment.shader_test').read_bytes(),check=True,timeout=10)
cmd='PATH=/run/cube-vm-tools:/bin:/sbin HOME=/run/constant-fragment-array-001 AMD_DEBUG=check_vm,ib,vs,ps PIGLIT_PLATFORM=surfaceless_egl EGL_PLATFORM=surfaceless TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 TABOR_IB_CAPTURE_DIR=/run/constant-fragment-array-001 TABOR_SHADER_CAPTURE_DIR=/run/constant-fragment-array-001 MESA_SHADER_CACHE_DISABLE=true GALLIUM_DRIVER=radeonsi MESA_LOADER_DRIVER_OVERRIDE=radeonsi '+root+'/lib/ld.so.1 --library-path '+root+'/lib:'+root+'/usr/lib '+root+'/usr/bin/shader_runner_gles2 /run/constant-fragment-array-001/cube.shader_test -auto -fbo'
# Isolated kernel trace instance; capture VA mappings/PTE publication before
# the application creates its VM. No register probing or GPU work from tracing.
trace='/sys/kernel/debug/tracing/instances/tabor-array-constant-fragment'
get('mkdir -p /sys/kernel/debug; mount -t debugfs debugfs /sys/kernel/debug || test -d /sys/kernel/debug/tracing')
get('mkdir '+trace)
events=['amdgpu_vm_bo_map','amdgpu_vm_bo_unmap','amdgpu_vm_bo_update','amdgpu_vm_bo_mapping','amdgpu_vm_bo_cs','amdgpu_vm_set_ptes','amdgpu_vm_copy_ptes','amdgpu_vm_update_ptes','amdgpu_vm_flush','amdgpu_vm_grab_id','amdgpu_sched_run_job']
for event in events:get('echo 1 > '+trace+'/events/amdgpu/'+event+'/enable')
get('echo 1 > '+trace+'/tracing_on')
tracefile=(d/'vm-trace.txt').open('wb')
tracer=subprocess.Popen(ssh+['cat '+trace+'/trace_pipe'],stdout=tracefile,stderr=subprocess.DEVNULL,start_new_session=True)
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
  captures=d/'captures';captures.mkdir()
  for name in get('ls /run/constant-fragment-array-001').splitlines():
   assert '/' not in name and name not in ('.','..')
   p=subprocess.run(ssh+['cat /run/constant-fragment-array-001/'+name],capture_output=True,timeout=15)
   if p.returncode==0:(captures/name).write_bytes(p.stdout)
  kernel=(d/'kmsg.txt').read_text(errors='replace').split('TABOR_CUBE_VM_OFFSCREEN_BEGIN')[-1]
  result['gpu_fault_observed']=any(x in kernel.lower() for x in ['vm fault','gpu fault','ring gfx timeout','gpu reset'])
  readbacks=re.findall(rb'TABOR_SHADER_READBACK va=0x([0-9a-f]+) bytes=(\d+) match=(\d+) first_mismatch=(\d+)',out)
  result['shader_readbacks']=[dict(va=a.decode(),bytes=int(n),match=int(m),first_mismatch=int(f)) for a,n,m,f in readbacks]
  result['shader_readback_gate']=len(readbacks)>=3 and all(m==b'1' for a,n,m,f in readbacks)
  compute_ids=set(re.findall(rb'TABOR_IB_CAPTURE submit=(\d+) ip=1',out))
  publication_checks={}
  for submit in compute_ids:
   pairs=list(captures.glob('ib-'+submit.decode()+'-chunk-*-published.bin'))
   publication_checks[submit.decode()]=bool(pairs) and all(f.read_bytes()==f.with_name(f.name.replace('-published.bin','-canonical.bin')).read_bytes() for f in pairs)
  result['compute_publications']=publication_checks
  result['compute_publication_gate']=bool(publication_checks) and all(publication_checks.values())
  result['shader_readback_requested']=False
  result['passed']=result['compute_publication_gate'] and result['exit']==0 and not result['gpu_fault_observed'] and b'"result": "pass"' in out and b'ACO ERROR' not in out
  (d/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
 finally:
  os.killpg(logger.pid,signal.SIGTERM);logger.wait(timeout=5)
  try:
   get('echo 0 > '+trace+'/tracing_on')
   (d/'trace-stats.txt').write_text(get('cat '+trace+'/per_cpu/cpu0/stats; cat '+trace+'/per_cpu/cpu1/stats'))
  finally:
   if tracer.poll() is None:os.killpg(tracer.pid,signal.SIGTERM)
   tracer.wait(timeout=5);tracefile.close()

