#!/usr/bin/env python3
"""Package tabor-spe-libgomp-dev: OpenMP compile/link files for the lane cross compiler.

The lane cross toolchain (tabor-spe-toolchain 14.2.0+spe5, /usr/lib/tabor-spe-toolchain) was configured with
--disable-libgomp, so -fopenmp has no omp.h / libgomp.spec / libgomp.so (gegl: meson dependency "openmp" not found).
GCC's front end always understands -fopenmp; only libgomp's files are missing. They come from the stage 1 cross
build of the same +spe5 source with libgomp enabled (gcc14-fortran-gomp-20261203-002), the compiler that built the
native gcc-14. Runtime: libgomp1, either the lane's tabor-spe-libgomp1 (Provides libgomp1) or the native toolchain's
libgomp1 (same 419 versioned exports, soname and FP ABI tag; +spe3, 2026-12-12: naming tabor-spe-libgomp1 forced its
gcc-14-base 14.2.0+spe5.2 next to native-built libraries that need libgfortran5's gcc-14-base 14.2.0+spe5.6).
This is the libgomp part of Debian's libgcc-14-dev.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--build', type=Path, required=True, help='gcc14-fortran-gomp-20261203-002 work dir')
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()

T = 'powerpc-linux-gnuspe'
version = '14.2.0+spe3'
assert (a.build / 'exit').read_text().strip() == 'done'   # the stage 1 recipe writes 'done' after make install
sdk = a.build / 'stage/opt/tabor-gcc14-candidate'
# Multiarch paths the cross compiler searches with --sysroot=/ (sysroot/usr/include/<T>, sysroot/usr/lib/<T>/): the
# lanes bind-mount /usr/lib/tabor-spe-toolchain read-only from the shared SDK (+spe1 put files there: Permission denied).
inc = f'usr/include/{T}'
lib = f'usr/lib/{T}'

a.output.mkdir(parents=True, exist_ok=False)
root = a.output / 'tree'
(root / inc).mkdir(parents=True)
(root / lib).mkdir(parents=True)
for h in ['omp.h', 'openacc.h', 'acc_prof.h']:
    shutil.copy2(sdk / f'lib/gcc/{T}/14.2.0/include' / h, root / inc / h)
shutil.copy2(sdk / T / 'lib/libgomp.spec', root / lib / 'libgomp.spec')
# link-time name -> the libgomp1 runtime installed next to it
(root / lib / 'libgomp.so').symlink_to('libgomp.so.1')
doc = root / 'usr/share/doc/tabor-spe-libgomp-dev'
doc.mkdir(parents=True)
(doc / 'README.tabor').write_text(__doc__ + f'\nsource build: {a.build.name} (configure.log sha256 '
                                  f'{hashlib.sha256((a.build / "configure.log").read_bytes()).hexdigest()})\n')
(root / 'DEBIAN').mkdir()
(root / 'DEBIAN/control').write_text(f'''Package: tabor-spe-libgomp-dev
Version: {version}
Architecture: powerpcspe
Multi-Arch: same
Section: libdevel
Priority: optional
Maintainer: Tabor lab <root@localhost>
Depends: libgomp1 (>= 14.2.0+spe5.2)
Description: GNU OpenMP development files for the Tabor e500v2 SPE cross compiler
 omp.h, openacc.h, acc_prof.h (/usr/include/<triplet>), libgomp.spec and the
 libgomp.so link (/usr/lib/<triplet>) for tabor-spe-toolchain (built
 --disable-libgomp), from the stage 1 cross build of the same GCC 14.2.0 +spe5
 source with libgomp enabled.
''')
deb = a.output / f'tabor-spe-libgomp-dev_{version}_powerpcspe.deb'
subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(root), str(deb)], check=True)
print(deb)
