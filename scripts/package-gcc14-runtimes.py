#!/usr/bin/env python3
"""Debhelper assembly of the recorded GCC14 runtime libraries, without installing.

Build-root providers have separate identities to coexist with native amd64
runtimes. They are never published as final target runtime replacements.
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
p.add_argument('--build-root-providers', action='store_true')
for key in ['qualified-sdk-receipt', 'compiler-policy', 'qualified-sdk-path']:
    p.add_argument('--' + key, type=Path)
a = p.parse_args()
def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
assert json.loads((a.build / 'receipt.json').read_text())['exit'] == 0
sdk = a.build / 'stage/opt/tabor-gcc14-candidate'
assert subprocess.check_output([str(sdk / 'bin/powerpc-linux-gnuspe-gcc'), '-dumpfullversion'], text=True).strip() == '14.2.0'
qualified_compiler = None
if not a.build_root_providers:
    from compiler_provenance import matches_qualified_compiler
    assert a.qualified_sdk_receipt and a.compiler_policy and a.qualified_sdk_path, 'Final runtime packaging requires qualified SDK provenance'
    policy = json.loads(a.compiler_policy.read_text())
    qualified_compiler = {'gcc_major': 14, 'sdk_receipt_sha256': sha(a.qualified_sdk_receipt)}
    assert matches_qualified_compiler({'compiler': qualified_compiler}, policy)
    qualified_sdk = json.loads(a.qualified_sdk_receipt.read_text())
    assert qualified_sdk['compiler_receipt_sha256'] == sha(a.build / 'receipt.json'), 'Runtime build differs from qualified SDK build'
version = '14.2.0+spe1' if a.build_root_providers else '14.2.0+spe2'
a.output.mkdir(parents=True, exist_ok=False)
tree = a.output / 'source'
debian = tree / 'debian'
debian.mkdir(parents=True)
runtime = tree / 'runtime'
runtime.mkdir()
items = [('libgcc-s1', 'libgcc_s.so.1', 'libgcc_s', '1'),
         ('libstdc++6', 'libstdc++.so.6.0.33', 'libstdc++', '6'),
         ('libatomic1', 'libatomic.so.1.2.0', 'libatomic', '1')]
names = {n: ('tabor-spe-' + n if a.build_root_providers else n) for n, *_ in items}
control = '''Source: tabor-gcc14-runtime
Section: libs
Priority: optional
Maintainer: Tabor lab <root@localhost>
Build-Depends: debhelper-compat (= 13)
Standards-Version: 4.7.0
Rules-Requires-Root: no
'''
inputs = {}
shlibs = ['libc 6 libc6 (>= 2.41)', 'libm 6 libc6 (>= 2.41)', 'ld 1 libc6 (>= 2.41)']
for original, filename, stem, abi in items:
    name = names[original]
    src = sdk / 'powerpc-linux-gnuspe/lib' / filename
    header = subprocess.check_output(['readelf', '-h', str(src)], text=True)
    dynamic = subprocess.check_output(['readelf', '-d', str(src)], text=True)
    assert all(x in header for x in ['ELF32', 'big endian', 'PowerPC'])
    soname = stem + '.so.' + abi
    assert '[' + soname + ']' in dynamic
    assert '(RPATH)' not in dynamic and '(RUNPATH)' not in dynamic
    shutil.copyfile(src, runtime / filename)
    inputs[filename] = sha(src)
    if filename != soname:
        (runtime / soname).symlink_to(filename)
    control += f'\nPackage: {name}\nArchitecture: powerpcspe\nMulti-Arch: same\n'
    if a.build_root_providers:
        control += f'Provides: {original} (= ${{binary:Version}})\n'
    else:
        # Existing consumers record the real build-root provider's name in
        # shlibs:Depends. The final library supplies the identical ABI under
        # its standard name; versioned aliases preserve those dependencies.
        alias = 'tabor-spe-' + original
        control += f'Provides: {alias} (= ${{binary:Version}})\nConflicts: {alias}\nReplaces: {alias}\n'
    control += f'Depends: ${{shlibs:Depends}}, ${{misc:Depends}}\nDescription: Recorded GCC14 SPE {original} runtime\n Real target library from the retained GCC14 compilation.\n'
    (debian / (name + '.install')).write_text('runtime/' + filename + ' usr/lib/powerpc-linux-gnuspe/\n' +
        ('runtime/' + soname + ' usr/lib/powerpc-linux-gnuspe/\n' if filename != soname else ''))
    (debian / (name + '.docs')).write_text('licenses/*\n')
    shlibs.append(f'{stem} {abi} {name} (>= {version})')
devname = 'tabor-spe-libatomic-dev' if a.build_root_providers else 'libatomic-14-dev'
atomic_archive = sdk / 'powerpc-linux-gnuspe/lib/libatomic.a'
shutil.copyfile(atomic_archive, runtime / 'libatomic.a')
inputs['libatomic.a'] = sha(atomic_archive)
if qualified_compiler:
    for filename, digest in inputs.items():
        assert sha(a.qualified_sdk_path / 'powerpc-linux-gnuspe/lib' / filename) == digest, 'Final runtime bytes differ from qualified installed SDK: ' + filename

(runtime / 'libatomic.so').symlink_to('libatomic.so.1')
control += f'\nPackage: {devname}\nArchitecture: powerpcspe\nMulti-Arch: same\nDepends: ${{misc:Depends}}, {names["libatomic1"]} (= ${{binary:Version}})\nDescription: Recorded GCC14 SPE atomic development library\n Static library and linker symlink from the retained GCC14 compilation.\n'
if not a.build_root_providers:
    control += 'Provides: tabor-spe-libatomic-dev (= ${binary:Version})\nConflicts: tabor-spe-libatomic-dev\nReplaces: tabor-spe-libatomic-dev\n'
(debian / (devname + '.install')).write_text('runtime/libatomic.a usr/lib/powerpc-linux-gnuspe/\nruntime/libatomic.so usr/lib/powerpc-linux-gnuspe/\n')
(debian / (devname + '.docs')).write_text('licenses/*\n')
(debian / 'control').write_text(control)
(debian / 'shlibs.local').write_text('\n'.join(shlibs) + '\n')
(debian / 'changelog').write_text(f'''tabor-gcc14-runtime ({version}) tabor-trixie; urgency=medium

  * Package recorded GCC14 SPE runtime output with compiler provenance.

 -- Tabor lab <root@localhost>  Fri, 13 Nov 2026 07:00:00 +0000
''')
(debian / 'rules').write_text('''#!/usr/bin/make -f
%:
	dh $@
override_dh_auto_configure:
override_dh_auto_build:
	sha256sum -c runtime-files.sha256
override_dh_auto_test:
override_dh_dwz:
	# Preserve the recorded library bytes.
override_dh_strip:
	# Retain recorded bytes; target execution and stripping are separate stages.
override_dh_shlibdeps:
	dh_shlibdeps -- -l$(CURDIR)/runtime -l''' + str(sdk / 'sysroot/lib') + '\n')
(debian / 'rules').chmod(0o755)
(tree / 'runtime-files.sha256').write_text(''.join(h + '  runtime/' + n + '\n' for n, h in inputs.items()))
licenses = tree / 'licenses'
licenses.mkdir()
for filename in ['COPYING3', 'COPYING3.LIB', 'COPYING.RUNTIME']:
    shutil.copyfile(a.source / filename, licenses / filename)
shutil.copyfile(a.build / 'receipt.json', licenses / 'compiler-build-receipt.json')
(debian / 'copyright').write_text('GCC14 runtime libraries; upstream copyright and license texts retained in licenses.\nGPL-3.0-or-later with GCC Runtime Library Exception 3.1.\n')
tools = a.output / 'native-tools'
tools.mkdir()
for name in ['objdump', 'objcopy', 'strip']:
    tool = Path('/usr/bin/powerpc-linux-gnu-' + name)
    assert tool.is_file()
    (tools / ('powerpc-linux-gnuspe-' + name)).symlink_to(tool)
record = {'status': 'preparing', 'gcc_major': 14, 'build_root_only': a.build_root_providers,
          'compiler_receipt_sha256': sha(a.build / 'receipt.json'), 'input_libraries': inputs,
          'recipe_sha256': sha(Path(__file__)), 'packages': {}, 'target_installed': False}
if qualified_compiler:
    record.update(compiler=qualified_compiler, package='tabor-gcc14-runtime',
                  source_version=version, build_profiles='recorded-runtime-packaging',
                  bootstrap=False, required_full_rebuild=False,
                  scope='Debhelper packaging of exact qualified GCC14 runtime bytes; no compiler rebuild',
                  qualified_sdk_path=str(a.qualified_sdk_path))
try:
    with (a.output / 'build.log').open('w') as log:
        subprocess.run(['dpkg-buildpackage', '-a', 'powerpcspe', '-B', '-us', '-uc'], cwd=tree,
                       env={**os.environ, 'LC_ALL': 'C.UTF-8', 'PATH': str(tools) + ':' + os.environ['PATH']}, stdout=log, stderr=subprocess.STDOUT, check=True)
    for f in a.output.glob('*.deb'):
        arch = subprocess.check_output(['dpkg-deb', '-f', str(f), 'Architecture'], text=True).strip()
        assert arch == 'powerpcspe'
        record['packages'][f.name] = {'sha256': sha(f), 'bytes': f.stat().st_size, 'architecture': arch}
    assert len(record['packages']) == len(items) + 1
    record['status'] = 'debian-packages-built-not-target-installed'
except BaseException as error:
    record.update(status='failed', error=str(error))
    raise
finally:
    (a.output / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
