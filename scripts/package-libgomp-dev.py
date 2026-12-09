#!/usr/bin/env python3
"""Package tabor-spe-libgomp-dev: OpenMP compile/link files for the lane cross compiler.

The lane cross toolchain (tabor-spe-toolchain 14.2.0+spe5, /usr/lib/tabor-spe-toolchain) was configured with
--disable-libgomp, so -fopenmp has no omp.h / libgomp.spec / libgomp.so (gegl: meson dependency "openmp" not found).
GCC's front end always understands -fopenmp; only libgomp's files are missing. They come from the stage 1 cross
build of the same +spe5 source with libgomp enabled (gcc14-fortran-gomp-20261203-002), the compiler that built the
native gcc-14. Runtime: tabor-spe-libgomp1 (Provides libgomp1). This is the libgomp part of Debian's libgcc-14-dev.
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
version = '14.2.0+spe1'
assert (a.build / 'exit').read_text().strip() == 'done'   # the stage 1 recipe writes 'done' after make install
sdk = a.build / 'stage/opt/tabor-gcc14-candidate'
gcc_lib = f'usr/lib/tabor-spe-toolchain/lib/gcc/{T}/14.2.0'

a.output.mkdir(parents=True, exist_ok=False)
root = a.output / 'tree'
(root / gcc_lib / 'include').mkdir(parents=True)
for h in ['omp.h', 'openacc.h', 'acc_prof.h']:
    shutil.copy2(sdk / f'lib/gcc/{T}/14.2.0/include' / h, root / gcc_lib / 'include' / h)
shutil.copy2(sdk / T / 'lib/libgomp.spec', root / gcc_lib / 'libgomp.spec')
# link-time name -> the runtime tabor-spe-libgomp1 installs (sysroot / in the lanes)
(root / gcc_lib / 'libgomp.so').symlink_to(f'/usr/lib/{T}/libgomp.so.1')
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
Depends: tabor-spe-libgomp1 (>= 14.2.0+spe5.2)
Description: GNU OpenMP development files for the Tabor e500v2 SPE cross compiler
 omp.h, openacc.h, acc_prof.h, libgomp.spec and the libgomp.so link for
 tabor-spe-toolchain (built --disable-libgomp), from the stage 1 cross build of
 the same GCC 14.2.0 +spe5 source with libgomp enabled.
''')
deb = a.output / f'tabor-spe-libgomp-dev_{version}_powerpcspe.deb'
subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(root), str(deb)], check=True)
print(deb)
