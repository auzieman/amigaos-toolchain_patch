#!/bin/sh
# glamor fault: auzieman's Mesa (Debian 25.0.7-2+deb13u1 + his candidate chain + polaris-be-20261113 + the
# four 2026-11-17 patches; reconstructed by apply-auz-mesa.sh in src-mesa25-auz, source hashes checked
# against his evidence JSONs), built with GLX (-Dplatforms=x11 -Dglx=dri) and the same stage and options
# as the 26.2.3 control build, so the only variable on the board is the Mesa tree. Output mesa-spe-work/mesa25-auz-glx/out.
set -e
W=/srv/data1/tabor-build/work/mesa-spe-work; S=/srv/data1/tabor-build/work/gcc14-pkgsdk-003/out/usr/lib/tabor-spe-toolchain
M=$W/mesa25-auz-glx
[ -d $M ] || { mkdir -p $M; cp -a $W/mesa-spe-glx/stage $M/stage; }
# libXxf86vm (Debian 1:1.1.4-1, hashes checked against its .dsc): Mesa's GLX/DRI path requires it, and
# the session chain does not build it. Autotools cross-build into the sysroot /usr.
if [ ! -e $M/stage/usr/lib/libXxf86vm.so.1 ]; then
docker run --rm -v $S:/usr/lib/tabor-spe-toolchain:ro -v $M:/m -v /srv/data1/tabor-build/work/e8/cache-xorg:/c:ro \
  -v /srv/data1/tabor-build/work/e8/spetools:/spetools:ro --entrypoint sh tabor-local/session -c '
set -e; export PATH=/spetools/bin:$PATH CC=/spetools/bin/powerpc-linux-gnuspe-gcc
export PKG_CONFIG_SYSROOT_DIR=/m/stage PKG_CONFIG_LIBDIR=/m/stage/usr/lib/pkgconfig:/m/stage/usr/share/pkgconfig
export CFLAGS="-O2 -g -I/m/stage/usr/include" LDFLAGS="-L/m/stage/usr/lib -Wl,-rpath-link,/m/stage/usr/lib"
rm -rf /tmp/xv; dpkg-source --no-check -x /c/libxxf86vm_1.1.4-1.dsc /tmp/xv > /dev/null; cd /tmp/xv
./configure --host=powerpc-linux-gnuspe --build=x86_64-linux-gnu --prefix=/usr --libdir=/usr/lib --disable-static --disable-malloc0returnsnull > /m/xxf86vm.log 2>&1
make -j8 >> /m/xxf86vm.log 2>&1; make DESTDIR=/m/stage install >> /m/xxf86vm.log 2>&1
find /m/stage/usr/lib -name "libXxf86vm.la" -delete; echo "built libXxf86vm"'
fi
# libelf (elfutils 0.192-4, the GCC14 sbuild packages): Mesa 25.0.7's radeonsi still requires it (26.x
# dropped it). Debian multiarch files flattened into the sysroot /usr/lib.
if [ ! -e $M/stage/usr/lib/libelf.so ]; then
  E=/srv/data1/tabor-build/linux-live-001/work/sbuild-elfutils-gcc14-002; X=$(mktemp -d)
  for d in libelf1t64 libelf-dev; do dpkg-deb -x $E/${d}_0.192-4_powerpcspe.deb $X; done
  cp -a $X/usr/lib/powerpc-linux-gnuspe/libelf* $M/stage/usr/lib/; cp -a $X/usr/include/* $M/stage/usr/include/
  sed 's|^libdir=.*|libdir=${prefix}/lib|' $X/usr/lib/powerpc-linux-gnuspe/pkgconfig/libelf.pc > $M/stage/usr/lib/pkgconfig/libelf.pc
  rm -rf $X; readelf -d $M/stage/usr/lib/libelf.so.1 | grep NEEDED; ls $M/stage/usr/lib | grep -E "^lib(z|zstd)\.so"
fi
cat > $M/cross-ppc.txt <<CF
[binaries]
c = 'powerpc-linux-gnuspe-gcc'
cpp = 'powerpc-linux-gnuspe-g++'
ar = 'powerpc-linux-gnuspe-ar'
strip = 'powerpc-linux-gnuspe-strip'
pkg-config = 'pkg-config'
exe_wrapper = ['qemu-ppc', '-cpu', 'e500v2', '-L', '/']

[properties]
pkg_config_libdir = ['/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/lib/pkgconfig', '/work/mesa25-auz-glx/stage/usr/lib/pkgconfig', '/work/mesa25-auz-glx/stage/usr/share/pkgconfig']
sys_root = '/work/mesa25-auz-glx/stage'

[built-in options]
c_args = ['-I/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/include', '-I/work/mesa25-auz-glx/stage/usr/include']
cpp_args = ['-I/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/include', '-I/work/mesa25-auz-glx/stage/usr/include']
c_link_args = ['-L/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/lib', '-Wl,-rpath-link,/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/lib', '-L/work/mesa25-auz-glx/stage/usr/lib', '-Wl,-rpath-link,/work/mesa25-auz-glx/stage/usr/lib']
cpp_link_args = ['-L/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/lib', '-Wl,-rpath-link,/work/mesa25-auz-glx/stage/opt/a1222-gl-spe3/lib', '-L/work/mesa25-auz-glx/stage/usr/lib', '-Wl,-rpath-link,/work/mesa25-auz-glx/stage/usr/lib']

[host_machine]
system = 'linux'
cpu_family = 'ppc'
cpu = 'ppc'
endian = 'big'
CF
cat > $M/run.sh <<'IN'
#!/bin/bash
set -e
export TC=powerpc-linux-gnuspe PREFIX=/opt/a1222-gl-spe3 M=/work/mesa25-auz-glx QEMU_CPU=e500v2 QEMU_L=/ TARGET_LIBDIR=/usr/lib/powerpc-linux-gnuspe
BLD=$M/build-glx; ST=$M/out
echo "== setup $(date -u +%T)"
[ -f $BLD/build.ninja ] || meson setup $BLD /mesa-src/mesa --cross-file $M/cross-ppc.txt --prefix=$PREFIX --libdir=lib \
  --buildtype=release -Db_ndebug=false \
  -Dplatforms=x11 -Degl=enabled -Dgbm=enabled -Dglx=dri -Dopengl=true -Dglvnd=disabled \
  -Dgles1=disabled -Dgles2=enabled -Dgallium-drivers=radeonsi,softpipe -Dvulkan-drivers= \
  -Dllvm=disabled -Damd-use-llvm=false -Ddraw-use-llvm=false -Dgallium-va=disabled -Dvideo-codecs= \
  -Dxmlconfig=disabled -Dexpat=disabled -Dzstd=disabled -Dvalgrind=disabled -Dlibunwind=disabled \
  -Dlmsensors=disabled -Dbuild-tests=false -Dtools= > $M/setup.log 2>&1 || { tail -40 $M/setup.log; exit 1; }
grep -E "^ +(glx|egl|platforms|opengl|gles)" $M/setup.log | head -8 || true
echo "== build $(date -u +%T)"
ninja -C $BLD > $M/ninja.log 2>&1 || { grep -E "error|FAILED" $M/ninja.log | head -30; exit 1; }
rm -rf $ST; DESTDIR=$ST meson install -C $BLD > $M/install.log 2>&1
ls $ST$PREFIX/lib | grep -iE "^lib(GL|EGL|GLES|gbm|gallium|glapi)" | tr '\n' ' '; echo
echo "== done $(date -u +%T)"
IN
docker run --rm --name mesa25-auz-glx -v $S:/usr/lib/tabor-spe-toolchain:ro -v $W:/work -v $W/env:/env:ro \
  -v $W/src-mesa25-auz:/mesa-src:ro --entrypoint bash tabor-local/mesa-spe /work/mesa25-auz-glx/run.sh
