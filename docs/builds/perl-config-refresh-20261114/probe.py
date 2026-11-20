"""Probe Debian Perl's native Configure path with qualified SPE tools, in a private binfmt namespace.
This generates measurement inputs only, never packages or a cross-build acceptance claim.
"""
import hashlib,json,os,shlex,subprocess,shutil
from pathlib import Path
B=Path('/srv/data1/tabor-build/linux-live-001')
W=B/'work/perl-native-config-probe-20261114-001'
SDK=Path('/srv/data1/tabor-shared-sdk/26ffb70b80ed99a56a5a8f091efb40162d61786ed00a0e138dea90228c746f3f/usr/lib/tabor-spe-toolchain')
Q=B/'work/qemu-spe-rounding-20261113-001/build/qemu-ppc'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if os.environ.get('TABOR_PRIVATE_BINFMT')!='1':
 W.mkdir(exist_ok=False)
 source=B/'work/port-netinstall-base-20261113-002-desktop-services-perl/sources'
 old=json.loads((source.parent/'receipt.json').read_text())
 for f in old['source_inputs']:
  p=source/f['filename'];assert sha(p)==f['sha256'],p
 with (W/'extract.log').open('w') as out:
  subprocess.run(['dpkg-source','--no-check','-x',str(next(source.glob('*.dsc'))),str(W/'source')],stdout=out,stderr=subprocess.STDOUT,check=True)
 env={**os.environ,'TABOR_PRIVATE_BINFMT':'1'}
 inner=W/'probe.py';inner.write_bytes(Path(__file__).read_bytes());inner.chmod(0o644)
 subprocess.run(['chown','-R','owner:owner',str(W)],check=True)
 subprocess.run(['runuser','-u','owner','--','unshare','--user','--map-root-user','--mount','python3',str(inner)],env=env,check=True)
 raise SystemExit()
subprocess.run(['mount','--make-rprivate','/'],check=True)
subprocess.run(['mount','-t','binfmt_misc','binfmt_misc','/proc/sys/fs/binfmt_misc'],check=True)
magic=bytes.fromhex('7f454c4601020100000000000000000000020014')
mask=bytes.fromhex('fffffffffffffffcfffffffffffffffffffeffff')
escaped=lambda data:b''.join(bytes([92])+b'x'+format(c,'02x').encode() for c in data)
with open('/proc/sys/fs/binfmt_misc/register','wb') as f:f.write(b':tabor-spe-config:M::'+escaped(magic)+b':'+escaped(mask)+b':'+str(Q).encode()+b':F')
root=W/'probe-sysroot'
if not root.exists():shutil.copytree(SDK/'sysroot',root,symlinks=True)
inputs=[]
for run in ['port-gcc14-workstation-factory-20261113-001-desktop-services-libxcrypt','port-gcc14-failure-retry-20261113-002-desktop-services-db5.3','port-gcc14-boot-media-20261113-003-base-libraries-gdbm']:
 rp=B/'work'/run/'receipt.json';record=json.loads(rp.read_text());assert record['compiler']['gcc_major']==14
 for name,entry in record['packages'].items():
  if not name.startswith(('libcrypt1_','libcrypt-dev_','libdb5.3-dev_','libdb5.3t64_','libgdbm')) or 'dbgsym' in name:continue
  pkg=rp.parent/name;assert sha(pkg)==entry['sha256']
  subprocess.run(['dpkg-deb','-x',str(pkg),str(root)],check=True)
  inputs.append({'receipt':str(rp),'receipt_sha256':sha(rp),'file':name,'sha256':sha(pkg)})
(W/'probe-library-inputs.json').write_text(json.dumps(inputs,indent=2))
wrappers=W/'bin';wrappers.mkdir(exist_ok=True)
for tool in ['gcc','cpp','g++']:
 p=wrappers/('powerpc-linux-gnuspe-'+tool)
 p.write_text('#!/bin/sh\nexec '+shlex.quote(str(SDK/'bin'/p.name))+' --sysroot='+shlex.quote(str(root))+' -I'+shlex.quote(str(root/'usr/include/powerpc-linux-gnuspe'))+' -L'+shlex.quote(str(root/'usr/lib/powerpc-linux-gnuspe'))+' "$@"\n');p.chmod(0o755)
if not (wrappers/'gcc').exists():(wrappers/'gcc').symlink_to('powerpc-linux-gnuspe-gcc')
env={**os.environ,'PATH':str(wrappers)+':'+str(SDK/'bin')+':'+os.environ['PATH'],
 'QEMU_CPU':'e500v2','QEMU_LD_PREFIX':str(root),
 'QEMU_SET_ENV':'LD_LIBRARY_PATH='+str(root/'usr/lib/powerpc-linux-gnuspe'),
 'DEB_HOST_ARCH':'powerpcspe','DEB_BUILD_ARCH':'powerpcspe',
 'DEB_HOST_ARCH_CPU':'powerpcspe','DEB_HOST_GNU_TYPE':'powerpc-linux-gnuspe',
 'DEB_BUILD_GNU_TYPE':'powerpc-linux-gnuspe','DEB_HOST_MULTIARCH':'powerpc-linux-gnuspe',
 'DEB_BUILD_MAINT_OPTIONS':'hardening=+all',
 'extra_path':'-Dlibpth='+str(root/'usr/lib/powerpc-linux-gnuspe')+' -Dloclibpth='+str(root/'usr/lib/powerpc-linux-gnuspe'),
 'DEB_CFLAGS_MAINT_APPEND':'-mcpu=8548 -mabi=spe -mspe -mfloat-gprs=double -mlong-double-128'}
# Equal tuples select only config.debian's native probing branch. This is a
# measurement harness on amd64, not a claim of native package building.
r={'status':'probing','scope':'Fresh SPE config measurements, not final cross configs or package build',
 'compiler_receipt_sha256':sha(B/'work/gcc14-sdk-package-20261113-005/receipt.json'),
 'emulator_sha256':sha(Q),'isolated_binfmt':True,'flavours':{}}
(W/'receipt.json').write_text(json.dumps(r,indent=2))
try:
 for flavour in ['static','shared','debug']:
  with (W/(flavour+'.log')).open('w') as out:
   p=subprocess.run(['bash','debian/config.debian','--'+flavour],cwd=W/'source',env=env,stdout=out,stderr=subprocess.STDOUT,timeout=900)
  config=W/'source'/('build-'+flavour)/'config.sh'
  r['flavours'][flavour]={'exit':p.returncode,'config_sha256':sha(config) if config.exists() else None}
  (W/'receipt.json').write_text(json.dumps(r,indent=2))
  assert p.returncode==0 and config.exists(),flavour+' probe failed or produced no configuration; inspect retained log'
 r['status']='measured-configs-require-review'
finally:(W/'receipt.json').write_text(json.dumps(r,indent=2))
