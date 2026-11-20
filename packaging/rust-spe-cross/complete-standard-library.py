#!/usr/bin/env python3
"""Repair a retained frozen Rust SPE build in a new candidate directory.

Run on the build server under the factory's CPU/memory limits. This never
changes the prior build or installs its outputs.
"""
import argparse, hashlib, json, os, shutil, subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--prior-build',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--rust-source',type=Path,required=True)
p.add_argument('--source-dsc',type=Path,required=True)
a=p.parse_args();w=a.output;w.mkdir(exist_ok=False)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
prior=json.loads((a.prior_build/'receipt.json').read_text());linker=prior['linker']
assert subprocess.check_output(['rustc','--version'],text=True).startswith('rustc 1.85.1 ')
for name in ('Cargo.toml','Cargo.lock'):
 if (a.prior_build/name).exists():shutil.copy2(a.prior_build/name,w/name)
for name in ('.cargo','src'):shutil.copytree(a.prior_build/name,w/name)
subprocess.run(['cp','--reflink=auto','-a',str(a.prior_build/'target'),str(w/'target')],check=True)
r={'status':'building-standard-library','linker':linker,'prior_receipt_sha256':sha(a.prior_build/'receipt.json'),'source_dsc_sha256':sha(a.source_dsc),'recipe_sha256':sha(Path(__file__)),'target_execution':False}
def save():(w/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 env={**os.environ,'RUSTC_BOOTSTRAP':'1','CARGO_BUILD_JOBS':'2','CARGO_TARGET_POWERPC_UNKNOWN_LINUX_GNUSPE_LINKER':linker,'CC_powerpc_unknown_linux_gnuspe':linker,'RUSTFLAGS':'-C target-cpu=e500'}
 subprocess.run(['cargo','build','--offline','--release','--target','powerpc-unknown-linux-gnuspe','-Zbuild-std=std,panic_abort,test'],cwd=w,env=env,check=True)
 deps=w/'target/powerpc-unknown-linux-gnuspe/release/deps';lib=w/'candidate/usr/lib/rustlib/powerpc-unknown-linux-gnuspe/lib';lib.mkdir(parents=True)
 for f in deps.glob('*.rlib'):shutil.copy2(f,lib/f.name)
 cmd=['rustc',str(a.rust_source/'library/panic_abort/src/lib.rs'),'--crate-name','panic_abort','--crate-type','rlib','--edition=2021','--target=powerpc-unknown-linux-gnuspe','--sysroot',str(w/'candidate/usr'),'-C','target-cpu=e500','-C','panic=abort','-C','opt-level=3','-Zcrate-attr=feature(rustc_private)','-L','dependency='+str(lib)]
 for name in ('core','libc','cfg_if'):cmd+=['--extern',name+'='+str(next(lib.glob('lib'+name+'-*.rlib')))]
 cmd+=['-o',str(w/'panic-abort-fixed.rlib')]
 subprocess.run(cmd,env=env,check=True);shutil.copy2(w/'panic-abort-fixed.rlib',next(lib.glob('libpanic_abort-*.rlib')))
 source=w/'qualification.rs';source.write_text('#[test] fn arithmetic() { assert_eq!(std::hint::black_box(2)+2,4); } fn main() { println!("SPE Rust complete"); }\n')
 base=['rustc',str(source),'--target=powerpc-unknown-linux-gnuspe','--sysroot',str(w/'candidate/usr'),'-C','target-cpu=e500','-C','linker='+linker]
 for name,flags in [('unwind',[]),('abort',['-C','panic=abort']),('test',['--test'])]:subprocess.run(base+flags+['-o',str(w/('qualification-'+name))],check=True)
 r.update(status='cross-built-not-target-tested',panic_abort_command=cmd,checks=['unwind compile','abort compile','test harness compile'])
except BaseException as e:
 r.update(status='failed',error=str(e));raise
finally:save()
