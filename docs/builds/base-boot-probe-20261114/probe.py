"""Retain a fresh GCC14 static-shell boot and attempt Debian base assembly separately."""
import hashlib,json,os,shlex,subprocess,time
from pathlib import Path
B=Path('/srv/data1/tabor-build/linux-live-001')
W=B/'work/base-boot-probe-20261114-001'
W.mkdir(exist_ok=False)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
project=B/'submissions/port-netinstall-base-20261113-002/project'
bash=B/'work/port-gcc14-boot-media-20261113-003-desktop-services-bash'
r=json.loads((bash/'receipt.json').read_text())
assert r['compiler']['gcc_major']==14
pkg=next(bash/n for n in r['packages'] if n.startswith('bash-static_'))
assert sha(pkg)==r['packages'][pkg.name]['sha256']
root=W/'probe-root';root.mkdir()
subprocess.run(['dpkg-deb','-x',str(pkg),str(root)],check=True)
exe=next(p for p in root.rglob('bash-static') if p.is_file())
subprocess.run(['readelf','-l',str(exe)],stdout=(W/'bash-program-headers.txt').open('w'),check=True)
(root/'bin').mkdir(exist_ok=True)
(root/'bin/bash').symlink_to('/'+str(exe.relative_to(root)))
(root/'dev').mkdir();os.mknod(root/'dev/console',0o020600,os.makedev(5,1))
(root/'init').write_text('#!/bin/bash\nprintf "GCC14_BASH_BOOT_READY\\n"\nexec /bin/bash --noprofile --norc -i\n')
(root/'init').chmod(0o755)
with (W/'probe.cpio').open('wb') as out:
 find=subprocess.Popen(['find','.','-print0'],cwd=root,stdout=subprocess.PIPE)
 subprocess.run(['cpio','--null','-o','--format=newc','--quiet'],cwd=root,stdin=find.stdout,stdout=out,check=True)
 find.stdout.close();assert find.wait()==0
kernel=B/'work/qemu-live-007/output/vmlinux'
cmd=['qemu-system-ppc','-M','ppce500','-cpu','e500v2','-accel','tcg','-smp','2','-m','512M','-display','none','-monitor','none','-nic','none','-no-reboot','-serial','stdio','-kernel',str(kernel),'-initrd',str(W/'probe.cpio'),'-append','console=ttyS0,115200 rdinit=/init panic=-1']
result={'scope':'GCC14 Debian bash-static diagnostic boot; not an installed Debian base','kernel_sha256':sha(kernel),'package':pkg.name,'package_sha256':sha(pkg),'build_receipt_sha256':sha(bash/'receipt.json'),'compiler':r['compiler'],'command':cmd}
with (W/'serial.log').open('wb',buffering=0) as out:
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=out,stderr=subprocess.STDOUT)
 try:
  until=time.monotonic()+60;sent=False
  while time.monotonic()<until:
   data=(W/'serial.log').read_bytes()
   if b'GCC14_BASH_BOOT_READY' in data and not sent:
    time.sleep(.3)
    p.stdin.write(b'printf "BASH_VERSION=%s\\n" "$BASH_VERSION"; v=$((123 * 456)); if test "$v" = 56088; then printf "GCC14_SHELL_EXECUTION_PASS\\n"; fi\n');p.stdin.flush();sent=True
   if b'\nGCC14_SHELL_EXECUTION_PASS\r\n' in data or p.poll() is not None:break
   time.sleep(.2)
 finally:
  p.terminate()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill();p.wait()
result['passed']=b'\nGCC14_SHELL_EXECUTION_PASS\r\n' in (W/'serial.log').read_bytes()
result['serial_sha256']=sha(W/'serial.log')
(W/'boot-result.json').write_text(json.dumps(result,indent=2))
print('GCC14 static-shell boot passed:',result['passed'],flush=True)
# Archive only genuine successful GCC14 Debian outputs, preserving original receipts.
inputs=[];seen=set();conflicts=[]
for rp in sorted((B/'work').glob('*/receipt.json'),key=lambda p:p.stat().st_mtime,reverse=True):
 try:q=json.loads(rp.read_text())
 except (ValueError,OSError):continue
 if q.get('status')!='debian-packages-built-not-target-installed' or q.get('compiler',{}).get('gcc_major')!=14 or q.get('build_root_only') or q.get('required_full_rebuild'):continue
 packages={n:e for n,e in q.get('packages',{}).items() if n.endswith('.deb')}
 if not packages:continue
 duplicates=[n for n in packages if n in seen]
 if duplicates:
  # Retain whole, newest accepted source receipt. Never silently mix rebuilt payloads.
  conflicts.append({'receipt':str(rp.relative_to(B)),'overlap':duplicates});continue
 seen.update(packages)
 inputs.append({'receipt':str(rp.relative_to(B)),'receipt_sha256':sha(rp),'kind':'debian-build','component':'main'})
manifest={'schema':1,'architectures':['powerpcspe'],'suite':'tabor-trixie','components':['main'],'status':'GCC14 candidate for base assembly; not boot-qualified','inputs':inputs}
(W/'manifest.json').write_text(json.dumps(manifest,indent=2));(W/'overlapping-receipts.json').write_text(json.dumps(conflicts,indent=2))
cmd=['python3',str(project/'scripts/build-private-apt-archive.py'),'--project',str(project),'--base',str(B),'--manifest',str(W/'manifest.json'),'--output',str(W/'repo'),'--gnupg-home','/srv/data1/tabor-build/archive-signing','--image-id','sha256:'+sha(W/'manifest.json')]
with (W/'archive.log').open('w') as out:subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,check=True)
# Real mmdebstrap invocation: no host package installation or legacy GCC8 target fallback.
sources='deb [signed-by='+str(W/'repo/keyrings/tabor-archive.gpg')+'] file:'+str(W/'repo')+' tabor-trixie main'
cmd=['mmdebstrap','--mode=root','--architectures=powerpcspe','--variant=minbase','--include=apt,bash,coreutils,dpkg,base-passwd,passwd,login,debconf,perl-base,libpam-runtime,libpam-modules,systemd-sysv,udev,openssh-server','tabor-trixie',str(W/'installed-root'),sources]
(W/'assembly-command.json').write_text(json.dumps(cmd,indent=2))
with (W/'assembly.log').open('w') as out:
 p=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,timeout=240)
(W/'assembly-result.json').write_text(json.dumps({'exit':p.returncode,'root_boot_tested':False,'log_sha256':sha(W/'assembly.log'),'command':cmd},indent=2))
print('Debian base assembly exit:',p.returncode,flush=True)
