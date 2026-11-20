#!/usr/bin/env python3
"""Package recorded SPE Rust standard-library output; qualify before admitting."""
import argparse,pathlib,json,subprocess,hashlib,shutil
p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--qualification',type=pathlib.Path,required=True);p.add_argument('--version',default='1.85.1+spe1');p.add_argument('--library-dir',type=pathlib.Path);p.add_argument('--source-dir',type=pathlib.Path);a=p.parse_args()
r=json.loads((a.build/'receipt.json').read_text());assert r['status']=='cross-built-not-target-tested'
a.output.mkdir(exist_ok=False)
root=a.output/'root';lib=root/'usr/lib/rustlib/powerpc-unknown-linux-gnuspe/lib';lib.mkdir(parents=True)
for f in (a.library_dir or a.build/'target/powerpc-unknown-linux-gnuspe/release/deps').glob('*.rlib'):shutil.copy2(f,lib/f.name)
assert len(list(lib.glob('libstd-*.rlib')))==1
binary=root/'usr/bin';binary.mkdir(parents=True)
wrapper=binary/'powerpc-linux-gnuspe-rustc'
wrapper.write_text('#!/bin/sh\nexec /usr/bin/rustc --target=powerpc-unknown-linux-gnuspe -C target-cpu=e500 -C linker=/usr/bin/powerpc-linux-gnuspe-gcc "$@"\n');wrapper.chmod(0o755)
# Validate the packaged sysroot layout using the exact native Debian compiler.
subprocess.run(['rustc','--target=powerpc-unknown-linux-gnuspe','--sysroot',str(root/'usr'),'-C','target-cpu=e500','-C','linker='+r['linker'],str(a.qualification),'-o',str(a.output/'qualification')],check=True)
# A complete cross support package must support both panic modes and libtest.
if a.version != '1.85.1+spe1':
 assert len(list(lib.glob('libtest-*.rlib')))==1
 for name,flags in [('abort',['-C','panic=abort']),('test',['--test'])]:
  subprocess.run(['rustc','--target=powerpc-unknown-linux-gnuspe','--sysroot',str(root/'usr'),'-C','target-cpu=e500','-C','linker='+r['linker'],*flags,str(a.qualification),'-o',str(a.output/('qualification-'+name))],check=True)
control=root/'DEBIAN';control.mkdir()
(control/'control').write_text(f'''Package: tabor-rust-spe-cross
Version: {a.version}
Architecture: all
Multi-Arch: foreign
Maintainer: Tabor SPE lab <root@localhost>
Depends: rustc:amd64 (= 1.85.1+dfsg1-1+deb13u1), tabor-spe-toolchain:amd64 (= 14.2.0+spe5)
Description: Native Debian Rust compiler support for the SPE cross target
 Cross standard-library archives built from frozen Debian Rust 1.85.1 sources
 for powerpc-unknown-linux-gnuspe, plus an architecture-prefixed compiler wrapper.
 The real compiler runs on amd64 and the qualified GCC14 SPE driver links target
 programs. This is build-host tooling, not a native A1222 Rust compiler.
''')
docs=root/'usr/share/doc/tabor-rust-spe-cross';docs.mkdir(parents=True)
for name in ['COPYRIGHT','LICENSE-APACHE','LICENSE-MIT']:
 source=(a.source_dir or a.build/'source')/name
 if source.exists():shutil.copy2(source,docs/name)
assert (docs/'COPYRIGHT').exists()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
manifest={str(f.relative_to(root)):sha(f) for f in root.rglob('*') if f.is_file()}
(docs/'build-input.json').write_text(json.dumps({'native_rust':subprocess.check_output(['rustc','--version','--verbose'],text=True),'source_receipt_sha256':sha(a.build/'receipt.json'),'source_dsc_sha256':sha(pathlib.Path('/srv/data1/tabor-build/linux-live-001/desktop-full-prerequisites-source-cache-001/rustc_1.85.1+dfsg1-1+deb13u1.dsc')),'files':manifest},indent=2)+'\n')
deb=a.output/('tabor-rust-spe-cross_'+a.version+'_all.deb')
subprocess.run(['dpkg-deb','--root-owner-group','-Zxz','-z1','--build',str(root),str(deb)],check=True)
out={'status':'cross-tool-package-built-awaiting-target-qualification','package':'tabor-rust-spe-cross','packages':{deb.name:{'sha256':sha(deb),'bytes':deb.stat().st_size}},'build_receipt_sha256':sha(a.build/'receipt.json'),'recipe_sha256':sha(pathlib.Path(__file__)),'qualification_sha256':sha(a.output/'qualification'),'target_execution':False}
(a.output/'receipt.json').write_text(json.dumps(out,indent=2)+'\n')
