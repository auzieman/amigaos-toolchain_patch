#!/usr/bin/env python3
"""Assemble a relocatable GCC14 SDK candidate; never install or promote it.

This packages recorded compiler output, not a Debian GCC source rebuild.
Runtime qualification and sbuild-root qualification remain separate gates.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--build', type=Path, required=True)
p.add_argument('--source', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--revision', type=int, default=4)
a = p.parse_args()
assert a.revision > 0

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

build = json.loads((a.build / 'receipt.json').read_text())
assert build['exit'] == 0
sdk = a.build / 'stage/opt/tabor-gcc14-candidate'
cc = sdk / 'bin/powerpc-linux-gnuspe-gcc'
version = subprocess.check_output([str(cc), '-dumpfullversion'], text=True).strip()
assert version == '14.2.0', version
assert subprocess.check_output([str(cc), '-dumpmachine'], text=True).strip() == 'powerpc-linux-gnuspe'
a.output.mkdir(parents=True, exist_ok=False)
root = a.output / 'root'
target = root / 'usr/lib/tabor-spe-toolchain'
shutil.copytree(sdk, target, symlinks=True)
removed = []
for f in target.rglob('*.la'):
    removed.append(str(f.relative_to(target)))
    f.unlink()
# Standard GCC subordinate-tool lookup, using Debian's native cross-binutils.
cross = target / 'powerpc-linux-gnuspe/bin'
cross.mkdir(exist_ok=True)
for name in ['ar', 'as', 'ld', 'nm', 'ranlib', 'readelf', 'objcopy', 'objdump', 'strip']:
    tool = Path('/usr/bin/powerpc-linux-gnu-' + name)
    assert tool.is_file(), tool
    link = cross / name
    if link.is_symlink():
        link.unlink()
    assert not link.exists(), link
    link.symlink_to(tool)
binpath = root / 'usr/bin'
binpath.mkdir(parents=True)
for f in (target / 'bin').iterdir():
    assert f.name.startswith('powerpc-linux-gnuspe-')
    (binpath / f.name).symlink_to('../lib/tabor-spe-toolchain/bin/' + f.name)
for name in ['ar', 'as', 'ld', 'nm', 'ranlib', 'readelf', 'objcopy', 'objdump', 'strip']:
    alias = binpath / ('powerpc-linux-gnuspe-' + name)
    assert not alias.exists()
    alias.symlink_to('powerpc-linux-gnu-' + name)
# Debian consumers use apt-installed target development files in their root.
# Keep raw SDK drivers available for explicit --sysroot reference probes.
for name in ['gcc', 'gcc-14.2.0', 'g++', 'c++', 'cpp']:
    entry = binpath / ('powerpc-linux-gnuspe-' + name)
    assert entry.is_symlink()
    entry.unlink()
    entry.write_text('#!/bin/sh\nexec /usr/lib/tabor-spe-toolchain/bin/powerpc-linux-gnuspe-' + name + ' --sysroot=/ "$@"\n')
    entry.chmod(0o755)
docs = root / 'usr/share/doc/tabor-spe-toolchain'
docs.mkdir(parents=True)
for name in ['COPYING', 'COPYING3', 'COPYING.LIB', 'COPYING3.LIB', 'COPYING.RUNTIME']:
    shutil.copyfile(a.source / name, docs / name)
shutil.copyfile(a.build / 'receipt.json', docs / 'compiler-build-receipt.json')
pkg_version = version + '+spe' + str(a.revision)
control = root / 'DEBIAN'
control.mkdir()
(control / 'control').write_text(f'''Package: tabor-spe-toolchain
Version: {pkg_version}
Architecture: amd64
Multi-Arch: foreign
Maintainer: Tabor lab <root@localhost>
Depends: libc6, libgmp10, libmpfr6, libmpc3, zlib1g, libzstd1, binutils-powerpc-linux-gnu (>= 2.38)
Description: Patched GCC14 SPE cross compiler and SDK candidate
 Recorded GCC14 compiler and target development sysroot for powerpcspe.
 This bootstrap SDK does not install target runtime packages on a target root.
''')
# Confirm relocation before producing a package; record every payload byte/link.
relocated = target / 'bin/powerpc-linux-gnuspe-gcc'
assert subprocess.check_output([str(relocated), '-dumpfullversion'], text=True).strip() == version
cc1 = Path(subprocess.check_output([str(relocated), '-print-prog-name=cc1'], text=True).strip()).resolve()
assert cc1.is_relative_to(target.resolve()), cc1
manifest = {}
for f in sorted(target.rglob('*')):
    if f.is_symlink():
        manifest[str(f.relative_to(target))] = {'link': os.readlink(f)}
    elif f.is_file():
        manifest[str(f.relative_to(target))] = {'sha256': sha(f)}
(docs / 'sdk-files.json').write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
package = a.output / f'tabor-spe-toolchain_{pkg_version}_amd64.deb'
subprocess.run(['dpkg-deb', '--root-owner-group', '-Zgzip', '-z1', '--build', str(root), str(package)], check=True)
record = {'status': 'native-toolchain-package-built-not-installed',
          'qualification_status': 'pending', 'version': pkg_version, 'gcc_major': 14,
          'package_sha256': sha(package), 'bytes': package.stat().st_size,
          'compiler_receipt_sha256': sha(a.build / 'receipt.json'),
          'compiler_sha256': sha(cc), 'frontend_sha256': sha(cc1),
          'recipe_sha256': sha(Path(__file__)), 'manifest_sha256': sha(docs / 'sdk-files.json'),
          'removed_libtool_archives': removed, 'target_installed': False,
          'package_loop_started': False, 'target_runtime_package': False}
(a.output / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
print(package)
