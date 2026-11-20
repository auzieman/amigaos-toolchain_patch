from pathlib import Path
import runpy,subprocess,json,shlex
w=Path(__file__).resolve().parent;d=w/'shader-publication-runtime';d.mkdir(exist_ok=False)
b=runpy.run_path('tabor-spe-toolchain/work/modular-usb-update-20261105-001/board_access.py')['base'];ssh=['ssh',*b,'root@192.168.1.249'];remote=['python3','lab/consolidation-20261002/r730-prep-20261031/remote.py'];source='/srv/data1/tabor-build/linux-live-001/work/mesa-shader-publication-20261113-001/qualification-002';root='/opt/tabor-shader-publication-20261113'
def get(c,timeout=20):
 p=subprocess.run(ssh+[c],capture_output=True,text=True,timeout=timeout);assert p.returncode==0,p.stderr;return p.stdout
pre=get('uname -r; cat /proc/sys/kernel/random/boot_id; cat /proc/mounts');(d/'before.txt').write_text(pre);assert pre.splitlines()[0]=='6.12.113-tabor-e2e-015'
r=subprocess.check_output(remote+['cat '+source+'/receipt.json']);(d/'runtime-receipt.json').write_bytes(r);receipt=json.loads(r);assert receipt['status']=='offline-qualified-runtime-not-deployed';assert receipt['target_gcc'].startswith('14.');assert receipt['cube']['compiler_errors']==[] and receipt['rgb']['compiler_errors']==[]
p=subprocess.Popen(remote+['cat '+source+'/runtime.tar'],stdout=subprocess.PIPE)
try:
 cmd="set -e; test ! -e "+root+"; trap 'sync; mount -o remount,ro /' EXIT; mount -o remount,rw /; mkdir "+root+"; /sbin/busybox-modules tar -xf - -C "+root
 q=subprocess.run(ssh+[cmd],stdin=p.stdout,capture_output=True,text=True,timeout=90);p.stdout.close();p.wait(timeout=10);assert q.returncode==0 and p.returncode==0,q.stderr
finally:
 if p.poll() is None:p.terminate();p.wait(timeout=10)
 get('sync; mount -o remount,ro /')
check=get('/sbin/busybox-modules sha256sum '+' '.join(shlex.quote(root+'/'+n) for n in receipt['files']),35);(d/'readback.sha256').write_text(check)
assert {p.removeprefix(root+'/'):h for h,p in (x.split(None,1) for x in check.splitlines())}==receipt['files']
state=get('uname -r; cat /proc/sys/kernel/random/boot_id; cat /proc/mounts');(d/'after.txt').write_text(state);assert pre.splitlines()[1]==state.splitlines()[1]
assert any(x.split()[1]=='/' and 'ro' in x.split()[3].split(',') for x in state.splitlines() if len(x.split())>3)
(d/'result.json').write_text(json.dumps({'status':'staged-and-hash-verified','root':root,'files_verified':len(receipt['files']),'root_readonly':True,'hardware_workload_submitted':False,'boot_unchanged':True},indent=2)+'\n');print('Combined GCC14 runtime staged; all payload hashes match. No render or reboot.')
