#!/usr/bin/env python3
"""Debhelper assembly of the native (host=target=powerpc-linux-gnuspe) GCC14 build, without installing.

Debian gcc-14 package names and layout: compilers under -14 names, driver programs in
/usr/libexec/gcc/powerpc-linux-gnuspe/14, link-time files in /usr/lib/gcc/powerpc-linux-gnuspe/14,
runtimes that are new to the archive (libgomp1, libgfortran5) in the multiarch directory.
libgcc-s1, libstdc++6 and libatomic1 are NOT rebuilt here: the archive's +spe2 runtimes stay the
providers and these packages depend on them. Depends come from each ELF's DT_NEEDED through an
explicit soname table (an unknown soname fails the run), not from dpkg-shlibdeps.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for key in ['build', 'source', 'output']:
    p.add_argument('--' + key, type=Path, required=True)
a = p.parse_args()


def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


receipt = json.loads((a.build / 'receipt.json').read_text())
assert receipt['exit'] == 0
stage = a.build / 'stage'
T = 'powerpc-linux-gnuspe'
GL = f'usr/lib/gcc/{T}/14'
GX = f'usr/libexec/gcc/{T}/14'
MA = f'usr/lib/{T}'
version = '14.2.0+spe5.8'

a.output.mkdir(parents=True, exist_ok=False)
tree = a.output / 'source'
debian = tree / 'debian'
debian.mkdir(parents=True)
root = tree / 'root'
shutil.copytree(stage, root, symlinks=True)

# Relocate target libraries to the Debian layout. Runtimes new to the archive go to the multiarch
# directory; link-time files (.a, .so links, specs, libgcc_s.so ld script) to the gcc library directory.
(root / MA).mkdir(parents=True)
lib = root / 'usr/lib'
for name in ['libgomp.so.1.0.0', 'libgfortran.so.5.0.0']:
    shutil.move(lib / name, root / MA / name)
for link, target in [('libgomp.so.1', 'libgomp.so.1.0.0'), ('libgfortran.so.5', 'libgfortran.so.5.0.0')]:
    (lib / link).unlink()
    (root / MA / link).symlink_to(target)
for name in ['libgomp.so', 'libgfortran.so', 'libstdc++.so']:
    (lib / name).unlink()
(root / GL / 'libgomp.so').symlink_to(f'/{MA}/libgomp.so.1')
(root / GL / 'libgfortran.so').symlink_to(f'/{MA}/libgfortran.so.5')
(root / GL / 'libstdc++.so').symlink_to(f'/{MA}/libstdc++.so.6')
for name in ['libgcc_s.so', 'libgomp.a', 'libgomp.spec', 'libgfortran.a', 'libgfortran.spec', 'libstdc++.a',
             'libstdc++fs.a', 'libstdc++exp.a', 'libsupc++.a']:
    shutil.move(lib / name, root / GL / name)
# Provided by the archive's +spe2 runtimes and libatomic-14-dev; libssp is unused with glibc; .la files dropped.
dropped = sorted(x.name for x in lib.iterdir() if x.is_file() or x.is_symlink())
for x in lib.iterdir():
    if x.is_file() or x.is_symlink():
        x.unlink()
for la in root.rglob('*.la'):
    la.unlink()
(root / 'usr/bin' / f'{T}-gcc-tmp').unlink()
# Debian gcc-14 keeps the python pretty-printers in libstdc++6-14-dbg; the info pages in gcc-14-doc.
shutil.rmtree(root / 'usr/share/info', ignore_errors=True)
# Canadian cross (build != host) defines CROSS_DIRECTORY_STRUCTURE, so collect2 looks for real-ld, collect-ld, then the
# build-time linker name (powerpc-linux-gnu-ld), never plain ld. No --with-ld (its configure probes would run the build
# host's x86 ld); real-ld in the libexec dir is collect2's hook for the default linker. Debian's native gcc finds ld in PATH.
(root / GX / 'real-ld').symlink_to('/usr/bin/ld')

packages = {
    'cpp-14': ['usr/bin/cpp-14', f'{GX}/cc1'],
    'gcc-14': ['usr/bin/gcc-14', 'usr/bin/gcc-ar-14', 'usr/bin/gcc-nm-14', 'usr/bin/gcc-ranlib-14', 'usr/bin/gcov-14',
               'usr/bin/gcov-dump-14', 'usr/bin/gcov-tool-14', 'usr/bin/lto-dump-14', f'usr/bin/{T}-gcc-14',
               f'usr/bin/{T}-gcc-ar-14', f'usr/bin/{T}-gcc-nm-14', f'usr/bin/{T}-gcc-ranlib-14', f'{GX}/collect2', f'{GX}/real-ld',
               f'{GX}/lto-wrapper', f'{GX}/lto1', f'{GX}/liblto_plugin.so', f'{GX}/install-tools', f'{GX}/plugin',
               f'{GL}/include-fixed', f'{GL}/install-tools', f'{GL}/plugin', 'usr/share/man'],
    'libgcc-14-dev': [f'{GL}/crtbegin.o', f'{GL}/crtbeginS.o', f'{GL}/crtbeginT.o', f'{GL}/crtend.o', f'{GL}/crtendS.o',
                      f'{GL}/ecrti.o', f'{GL}/ecrtn.o', f'{GL}/ncrti.o', f'{GL}/ncrtn.o', f'{GL}/libgcc.a',
                      f'{GL}/libgcc_eh.a', f'{GL}/libgcov.a', f'{GL}/libgcc_s.so', f'{GL}/include',
                      f'{GL}/libgomp.so', f'{GL}/libgomp.a', f'{GL}/libgomp.spec'],
    'g++-14': ['usr/bin/g++-14', 'usr/bin/c++-14', f'usr/bin/{T}-g++-14', f'usr/bin/{T}-c++-14', f'{GX}/cc1plus',
               f'{GX}/g++-mapper-server'],
    'libstdc++-14-dev': ['usr/include/c++', f'{GL}/libstdc++.so', f'{GL}/libstdc++.a', f'{GL}/libstdc++fs.a',
                         f'{GL}/libstdc++exp.a', f'{GL}/libsupc++.a', 'usr/share/gcc-14'],
    'gfortran-14': ['usr/bin/gfortran-14', f'usr/bin/{T}-gfortran-14', f'{GX}/f951'],
    'libgfortran-14-dev': [f'{GL}/finclude', f'{GL}/libgfortran.so', f'{GL}/libgfortran.a', f'{GL}/libgfortran.spec',
                           f'{GL}/libcaf_single.a'],
    'libgomp1': [f'{MA}/libgomp.so.1.0.0', f'{MA}/libgomp.so.1'],
    'libgfortran5': [f'{MA}/libgfortran.so.5.0.0', f'{MA}/libgfortran.so.5'],
    # Debian's marker package (docs only); gcc-defaults Build-Depends on it.
    'gcc-14-base': [],
    # Build-root identity for cross lanes: Multi-Arch: same gcc-14-base:powerpcspe must match the amd64 gcc-14-base
    # version in the sbuild root, so lanes get this name with a versioned Provides (the tabor-spe-<lib> pattern).
    'tabor-spe-gcc-14-base': [],
    # The same for libgomp1 (Multi-Arch: same, and the sbuild root has libgomp1:amd64 14.2.0-19): lanes linking OpenMP
    # need the powerpcspe runtime next to libgfortran5's gcc-14-base; the +spe5.2 lane runtime pinned its own base.
    'tabor-spe-libgomp1': [f'{MA}/libgomp.so.1.0.0', f'{MA}/libgomp.so.1'],
}
claimed = set()
for name, paths in packages.items():
    for path in paths:
        assert (root / path).exists() or (root / path).is_symlink(), path
        for f in [root / path] + (list((root / path).rglob('*')) if (root / path).is_dir() else []):
            if not f.is_dir() or f.is_symlink():
                claimed.add(f.relative_to(root).as_posix())
every = {f.relative_to(root).as_posix() for f in root.rglob('*') if not f.is_dir() or f.is_symlink()}
assert every == claimed, 'unpackaged: %s; missing: %s' % (sorted(every - claimed)[:20], sorted(claimed - every)[:20])

# DT_NEEDED -> dependency, per package.
sonames = {'libc.so.6': 'libc6 (>= 2.41)', 'libm.so.6': 'libc6 (>= 2.41)', 'ld.so.1': 'libc6 (>= 2.41)',
           'libgmp.so.10': 'libgmp10 (>= 2:6.3.0)', 'libmpfr.so.6': 'libmpfr6 (>= 4.2.2)', 'libmpc.so.3': 'libmpc3 (>= 1.3.1)',
           'libisl.so.23': 'libisl23 (>= 0.27)', 'libzstd.so.1': 'libzstd1 (>= 1.5.7)', 'libz.so.1': 'zlib1g (>= 1:1.3)',
           'libstdc++.so.6': 'libstdc++6 (>= 14.2.0)', 'libgcc_s.so.1': 'libgcc-s1 (>= 14.2.0)',
           'libgomp.so.1': 'libgomp1 (= ${binary:Version})', 'libgfortran.so.5': 'libgfortran5 (= ${binary:Version})'}
elf_deps = {}
for name, paths in packages.items():
    deps = set()
    for path in paths:
        for f in [root / path] + (list((root / path).rglob('*')) if (root / path).is_dir() else []):
            if f.is_symlink() or not f.is_file() or f.read_bytes()[:4] != b'\x7fELF':
                continue
            header = subprocess.check_output(['readelf', '-h', str(f)], text=True)
            if 'REL (Relocatable' in header:
                continue
            assert all(x in header for x in ['ELF32', 'big endian', 'PowerPC']), f
            dynamic = subprocess.check_output(['readelf', '-d', str(f)], text=True)
            assert '(RPATH)' not in dynamic and '(RUNPATH)' not in dynamic, f
            for line in dynamic.splitlines():
                if '(NEEDED)' in line:
                    so = line.split('[')[1].split(']')[0]
                    assert so in sonames, f'{f}: unmapped soname {so}'
                    if not (name in ('libgomp1', 'tabor-spe-libgomp1') and so == 'libgomp.so.1') and not (name == 'libgfortran5' and so == 'libgfortran.so.5'):
                        deps.add(sonames[so])
    elf_deps[name] = sorted(deps)

v = '(= ${binary:Version})'
extra = {
    'cpp-14': [f'gcc-14-base {v}'],
    'gcc-14': [f'cpp-14 {v}', f'libgcc-14-dev {v}', 'binutils (>= 2.44)', 'libc6-dev'],
    'libgcc-14-dev': ['libgcc-s1 (>= 14.2.0)', f'libgomp1 {v}', 'libatomic1 (>= 14.2.0)'],
    'g++-14': [f'gcc-14 {v}', f'libstdc++-14-dev {v}'],
    'libstdc++-14-dev': [f'libgcc-14-dev {v}', 'libstdc++6 (>= 14.2.0)', 'libc6-dev'],
    'gfortran-14': [f'gcc-14 {v}', f'libgfortran-14-dev {v}'],
    'libgfortran-14-dev': [f'libgcc-14-dev {v}', f'libgfortran5 {v}'],
    'libgomp1': [f'gcc-14-base {v}'], 'libgfortran5': [f'gcc-14-base {v}'], 'gcc-14-base': [], 'tabor-spe-gcc-14-base': [],
    'tabor-spe-libgomp1': [f'gcc-14-base {v}'],
}
desc = {'cpp-14': 'GNU C preprocessor', 'gcc-14': 'GNU C compiler', 'libgcc-14-dev': 'GCC support library (development files)',
        'g++-14': 'GNU C++ compiler', 'libstdc++-14-dev': 'GNU Standard C++ Library v3 (development files)',
        'gfortran-14': 'GNU Fortran compiler', 'libgfortran-14-dev': 'Runtime library for GNU Fortran applications (development files)',
        'libgomp1': 'GCC OpenMP (GOMP) support library', 'libgfortran5': 'Runtime library for GNU Fortran applications',
        'gcc-14-base': 'GCC, the GNU Compiler Collection (base package)',
        'tabor-spe-gcc-14-base': 'GCC base package, build-root provider of gcc-14-base for cross lanes',
        'tabor-spe-libgomp1': 'GCC OpenMP (GOMP) support library, build-root provider of libgomp1 for cross lanes'}
control = '''Source: tabor-gcc14-native
Section: devel
Priority: optional
Maintainer: Tabor lab <root@localhost>
Build-Depends: debhelper-compat (= 13)
Standards-Version: 4.7.0
Rules-Requires-Root: no
'''
for name, paths in packages.items():
    runtime = name in ('libgomp1', 'libgfortran5', 'gcc-14-base', 'tabor-spe-gcc-14-base', 'tabor-spe-libgomp1')
    control += f'\nPackage: {name}\nArchitecture: powerpcspe\n'
    control += 'Section: libs\nMulti-Arch: same\n' if runtime else ''
    control += 'Provides: gcc-14-base (= ${binary:Version})\n' if name == 'tabor-spe-gcc-14-base' else ''
    control += 'Provides: libgomp1 (= ${binary:Version})\n' if name == 'tabor-spe-libgomp1' else ''
    # Debian splits each compiler into <name> and <name>-<triplet> (the real binaries); gcc-defaults' native
    # gcc/g++/cpp/gfortran depend on the triplet names. Our packages carry the powerpc-linux-gnuspe-*-14 binaries.
    # Native: host = build, so these compilers are also the <name>-for-host Debian's gcc-defaults *-for-host packages
    # need (gfortran-for-host -> gfortran-14-for-host (>= 14.2.0-6~); lapack, cfitsio Build-Depend on it).
    if name in ('cpp-14', 'gcc-14', 'g++-14', 'gfortran-14'):
        control += f'Provides: {name}-{T} (= ${{binary:Version}}), {name}-for-host (= ${{binary:Version}})\n'
    control += 'Depends: ' + ', '.join(['${misc:Depends}'] + sorted(set(extra[name] + elf_deps[name]))) + '\n'
    control += (f'Description: {desc[name]} (Tabor native e500v2 SPE build)\n'
                ' GCC 14.2.0 +spe5 built for and running on powerpc-linux-gnuspe (Canadian cross from the\n'
                ' recorded +spe5 cross compiler); Debian gcc-14 package layout.\n')
    if paths:
        (debian / (name + '.install')).write_text(''.join(f'root/{x} {str(Path(x).parent)}/\n' for x in paths))
    (debian / (name + '.docs')).write_text('licenses/*\n')
(debian / 'control').write_text(control)
(debian / 'changelog').write_text(f'''tabor-gcc14-native ({version}) tabor-trixie; urgency=medium

  * Native GCC14 (C, C++, Fortran, OpenMP) from build gcc14-native-20261204-003 (assembler probes run
    with powerpc binutils: native TLS, REL16, PLTSEQ; -002 emitted __emutls_*).
  * +spe5.8: tabor-spe-libgomp1 shlibs map libgomp to libgomp1 (>= 14.2.0) (dpkg-shlibdeps had no
    dependency information for consumers linked in a cross root).
  * +spe5.7: tabor-spe-libgomp1, build-root provider of libgomp1 for cross lanes (OpenMP consumers that
    also need libgfortran5 could not combine the +spe5.2 lane runtime with this gcc-14-base).
  * +spe5.6: gcc-14 ships libexec real-ld -> /usr/bin/ld (collect2 found no linker in +spe5.5).
  * gcc-14-base marker package (gcc-defaults Build-Depends on it).
  * tabor-spe-gcc-14-base: build-root provider of gcc-14-base for cross lanes.
  * cpp/gcc/g++/gfortran-14 provide the Debian <name>-powerpc-linux-gnuspe names (gcc-defaults).
  * and the <name>-for-host names (native: host = build; gfortran-for-host).

 -- Tabor lab <root@localhost>  Sat, 12 Dec 2026 21:00:00 +0000
''')
(debian / 'rules').write_text('''#!/usr/bin/make -f
%:
	dh $@
override_dh_auto_configure:
override_dh_auto_build:
override_dh_auto_test:
override_dh_dwz:
	# dwz is not run on cross-built SPE objects.
override_dh_shlibdeps:
	# Depends are written from DT_NEEDED by package-gcc14-native.py (explicit soname table).
override_dh_makeshlibs:
	dh_makeshlibs -plibgomp1 -V'libgomp1 (>= 14.2.0)' -plibgfortran5 -V'libgfortran5 (>= 14.2.0)' -n
	# the build-root identity maps libgomp to the real runtime name, so packages built against it depend on libgomp1
	dh_makeshlibs -ptabor-spe-libgomp1 -V'libgomp1 (>= 14.2.0)' -n
''')
(debian / 'rules').chmod(0o755)
licenses = tree / 'licenses'
licenses.mkdir()
for filename in ['COPYING', 'COPYING3', 'COPYING.LIB', 'COPYING3.LIB', 'COPYING.RUNTIME']:
    shutil.copyfile(a.source / filename, licenses / filename)
shutil.copyfile(a.build / 'receipt.json', licenses / 'compiler-build-receipt.json')
(debian / 'copyright').write_text('GCC 14.2.0; upstream copyright and license texts retained in licenses.\n'
                                  'GPL-3.0-or-later; runtime libraries GPL-3.0-or-later with GCC Runtime Library Exception 3.1.\n')
tools = a.output / 'native-tools'
tools.mkdir()
for name in ['objdump', 'objcopy', 'strip']:
    tool = Path('/usr/bin/powerpc-linux-gnu-' + name)
    assert tool.is_file()
    (tools / ('powerpc-linux-gnuspe-' + name)).symlink_to(tool)
record = {'status': 'preparing', 'gcc_major': 14, 'source_version': version, 'package': 'tabor-gcc14-native',
          'compiler_receipt_sha256': sha(a.build / 'receipt.json'), 'recipe_sha256': sha(Path(__file__)),
          'dropped_from_usr_lib': dropped, 'depends_from_dt_needed': elf_deps, 'packages': {}, 'target_installed': False}
try:
    with (a.output / 'build.log').open('w') as log:
        subprocess.run(['dpkg-buildpackage', '-a', 'powerpcspe', '-B', '-us', '-uc', '-d'], cwd=tree,
                       env={**os.environ, 'LC_ALL': 'C.UTF-8', 'PATH': str(tools) + ':' + os.environ['PATH']},
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    for f in sorted(a.output.glob('*.*deb')):
        arch = subprocess.check_output(['dpkg-deb', '-f', str(f), 'Architecture'], text=True).strip()
        assert arch == 'powerpcspe'
        record['packages'][f.name] = {'sha256': sha(f), 'bytes': f.stat().st_size, 'architecture': arch}
    assert sum(1 for x in record['packages'] if x.endswith('.deb')) >= len(packages)
    record['status'] = 'debian-packages-built-not-target-installed'
except BaseException as error:
    record.update(status='failed', error=str(error))
    raise
finally:
    (a.output / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
