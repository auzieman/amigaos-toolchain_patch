import pathlib,subprocess,time,json,os
W=pathlib.Path('/srv/data1/tabor-build/linux-live-001/work/rust-spe-std-20261116-001')
r={'status':'waiting-for-native-tools','target_execution':False}
def save(): (W/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
try:
 save()
 while subprocess.run(['systemctl','is-active','--quiet','tabor-rust-host-tools']).returncode==0:time.sleep(5)
 subprocess.run(['rustc','--version','--verbose'],check=True)
 src=pathlib.Path('/usr/lib/rustlib/src/rust').resolve()
 assert (src/'library/Cargo.toml').is_file(), str(src)
 vendor=W/'source/vendor'
 if not vendor.is_dir():
  subprocess.run(['dpkg-source','--no-check-signature','-x','/srv/data1/tabor-build/linux-live-001/desktop-full-prerequisites-source-cache-001/rustc_1.85.1+dfsg1-1+deb13u1.dsc',str(W/'source')],check=True)
 assert vendor.is_dir(), 'Missing vendor source in frozen Debian source'
 (W/'.cargo').mkdir(exist_ok=True)
 (W/'.cargo/config.toml').write_text('[source.crates-io]\nreplace-with = "debian-vendor"\n[source.debian-vendor]\ndirectory = "'+str(vendor)+'"\n')
 (W/'Cargo.toml').write_text('[package]\nname="tabor-spe-std-probe"\nversion="0.1.0"\nedition="2021"\n')
 (W/'src').mkdir(exist_ok=True)
 (W/'src/main.rs').write_text('fn main() { let a: f64 = std::hint::black_box(1.25); let b: f64 = std::hint::black_box(2.5); assert_eq!(a+b,3.75); println!("SPE Rust std: {}", a+b); }\n')
 cc='/srv/data1/tabor-build/linux-live-001/work/spe-debian-tool-identities-20261116-002/sdk-inspection/usr/lib/tabor-spe-toolchain/bin/powerpc-linux-gnuspe-gcc'
 env=dict(os.environ,RUSTC_BOOTSTRAP='1',CARGO_BUILD_JOBS='2',CARGO_TARGET_POWERPC_UNKNOWN_LINUX_GNUSPE_LINKER=cc,CC_powerpc_unknown_linux_gnuspe=cc,RUSTFLAGS='-C target-cpu=e500')
 r.update(status='building-standard-library',source=str(src),linker=cc);save()
 subprocess.run(['cargo','build','--offline','--release','--target','powerpc-unknown-linux-gnuspe','-Zbuild-std=std,panic_abort'],cwd=W,env=env,check=True)
 exe=W/'target/powerpc-unknown-linux-gnuspe/release/tabor-spe-std-probe'
 subprocess.run(['powerpc-linux-gnu-readelf','-h',str(exe)],check=True)
 r.update(status='cross-built-not-target-tested',executable=str(exe));save()
except BaseException as e:
 r.update(status='failed',error=str(e));save();raise
