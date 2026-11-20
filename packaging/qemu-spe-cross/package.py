#!/usr/bin/env python3
"""Package the retained static SPE QEMU for Debian cross-exe-wrapper."""
import pathlib,subprocess,json,hashlib,shutil
B=pathlib.Path('/srv/data1/tabor-build/linux-live-001');S=B/'work/qemu-spe-default-20261115-001';W=B/'work/qemu-spe-cross-package-20261116-001';W.mkdir()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
binary=S/'build/qemu-ppc';assert 'statically linked' in subprocess.check_output(['file',str(binary)],text=True)
cc=B/'work/spe-debian-tool-identities-20261116-002/sdk-inspection/usr/lib/tabor-spe-toolchain/bin/powerpc-linux-gnuspe-gcc'
sysroot=subprocess.check_output([str(cc),'-print-sysroot'],text=True).strip();lib=pathlib.Path(subprocess.check_output([str(cc),'-print-file-name=libgcc_s.so.1'],text=True).strip()).parent
probe=B/'work/rust-spe-cross-package-20261116-001/qualification'
result=subprocess.check_output([str(binary),'-cpu','e500v2','-L',sysroot,'-E','LD_LIBRARY_PATH='+str(lib),str(probe)],text=True);assert result.startswith('PASS:')
root=W/'root';dest=root/'usr/lib/tabor-qemu-spe';dest.mkdir(parents=True);shutil.copy2(binary,dest/'qemu-ppc')
bindir=root/'usr/bin';bindir.mkdir();wrapper=bindir/'qemu-powerpcspe';wrapper.write_text('#!/bin/sh\nexec /usr/lib/tabor-qemu-spe/qemu-ppc -cpu e500v2 "$@"\n');wrapper.chmod(0o755)
docs=root/'usr/share/doc/tabor-qemu-spe';docs.mkdir(parents=True)
for name in ['COPYING','COPYING.LIB']:shutil.copy2(S/'source'/name,docs/name)
shutil.copy2(S/'intent.json',docs/'source-intent.json');shutil.copy2(B/'work/qemu-spe-rounding-20261113-001/rounding.patch',docs/'rounding.patch')
(root/'DEBIAN').mkdir();(root/'DEBIAN/control').write_text('''Package: tabor-qemu-spe
Version: 10.0.13+spe1
Architecture: amd64
Multi-Arch: foreign
Maintainer: Tabor SPE lab <root@localhost>
Description: Qualified static SPE emulator for Debian cross-execution
 Private QEMU 10.0.13 PowerPC user emulator with the retained SPE rounding
 correction and explicit e500v2 CPU selection. Supplies qemu-powerpcspe for
 Debian cross-exe-wrapper without replacing the system QEMU installation.
''')
f=W/'tabor-qemu-spe_10.0.13+spe1_amd64.deb';subprocess.run(['dpkg-deb','--root-owner-group','-Zgzip','-z1','--build',str(root),str(f)],check=True)
r={'status':'debian-packages-built-not-target-installed','package':'tabor-qemu-spe','native_dependency_provider':True,'packages':{f.name:{'sha256':sha(f),'bytes':f.stat().st_size}},'emulator_sha256':sha(binary),'source_commit':json.loads((S/'intent.json').read_text())['source_commit'],'qualification_sha256':sha(probe),'qualification_output':result,'recipe_sha256':sha(pathlib.Path(__file__)),'target_execution':'SPE probe under user emulator; same probe also passed physical A1222'}
(W/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
