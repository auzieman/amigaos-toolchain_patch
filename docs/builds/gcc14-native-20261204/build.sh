#!/bin/sh
# Stage 2 of the native-toolchain plan (2026-12-04): gcc-14 that runs ON powerpcspe (Canadian cross:
# build=x86_64, host=target=powerpc-linux-gnuspe), from the same +spe5 source as stage 1
# (gcc14-spe-port-20261107-001/modern + gcc14-zero-regs-20261113-001 powerpcspe.cc). Built by the stage 1 cross
# (gcc14-fortran-gomp-20261203-002, mounted at its configured prefix /opt/tabor-gcc14-candidate).
# Layout follows Debian gcc-14: /usr, -14 suffix, major-version dirs (lib/gcc/powerpc-linux-gnuspe/14), multiarch
# (t-linux: powerpc-linux-gnuspe), the board's native binutils (/usr/bin/as, ld: binutils 2.44-3+spe1).
# Host libraries (gmp, mpfr, mpc, isl, zstd) are the archive's powerpcspe debs, the ones the board installs.
# libitm off: its powerpc port needs POWER8 HTM builtins (__builtin_tbegin), absent on e500 (run -001 failed there).
# No --with-as/--with-ld: gcc/configure probes target assembler features with that path at build time, and
# /usr/bin/as here is x86 (run -002: gcc_cv_as_tls=no -> emulated TLS, __emutls_* in suitesparse). The target
# tools below are the powerpc binutils; the installed driver finds as/ld through PATH like Debian's gcc-14.
# Inputs read-only: /work/modern (source), /sdk-sysroot (glibc + kernel headers, flat layout), /hostdeps (*.deb).
set -eu
J=${J:-16}
mkdir -p /fresh/obj /fresh/stage /fresh/xtools/bin
cp -a /sdk-sysroot /fresh/sysroot
for d in /hostdeps/*.deb; do dpkg-deb -x "$d" /fresh/sysroot; done
M=/fresh/sysroot/usr/include/powerpc-linux-gnuspe
L=/fresh/sysroot/usr/lib/powerpc-linux-gnuspe
# powerpc-linux-gnuspe-* tools: the stage 1 compilers against the host sysroot, binutils from powerpc-linux-gnu.
for t in gcc g++ gfortran cpp; do
  printf '#!/bin/sh\nexec /opt/tabor-gcc14-candidate/bin/powerpc-linux-gnuspe-%s --sysroot=/fresh/sysroot "$@"\n' $t > /fresh/xtools/bin/powerpc-linux-gnuspe-$t
  chmod +x /fresh/xtools/bin/powerpc-linux-gnuspe-$t
done
for t in ar as ld nm objcopy objdump ranlib readelf strip; do
  ln -sf /usr/bin/powerpc-linux-gnu-$t /fresh/xtools/bin/powerpc-linux-gnuspe-$t
done
export PATH=/fresh/xtools/bin:$PATH
cd /fresh/obj
CPPFLAGS="-I$M" LDFLAGS="-L$L -Wl,-rpath-link,$L" \
AS_FOR_TARGET=powerpc-linux-gnuspe-as LD_FOR_TARGET=powerpc-linux-gnuspe-ld NM_FOR_TARGET=powerpc-linux-gnuspe-nm \
OBJDUMP_FOR_TARGET=powerpc-linux-gnuspe-objdump READELF_FOR_TARGET=powerpc-linux-gnuspe-readelf \
/work/modern/configure --build=x86_64-linux-gnu --host=powerpc-linux-gnuspe --target=powerpc-linux-gnuspe \
  --prefix=/usr --libexecdir=/usr/libexec --program-suffix=-14 --with-gcc-major-version-only \
  --with-build-sysroot=/fresh/sysroot \
  --enable-languages=c,c++,fortran --disable-bootstrap --disable-multilib --enable-multiarch --disable-nls \
  --enable-shared --enable-threads=posix --disable-libsanitizer --disable-libquadmath --disable-libitm --enable-libgomp \
  --enable-checking=release --with-cpu=8548 --with-long-double-128 --enable-e500-double \
  --with-gmp-include=$M --with-gmp-lib=$L --with-mpfr-include=/fresh/sysroot/usr/include --with-mpfr-lib=$L \
  --with-mpc-include=/fresh/sysroot/usr/include --with-mpc-lib=$L --with-isl-include=/fresh/sysroot/usr/include \
  --with-isl-lib=$L --with-zstd-include=/fresh/sysroot/usr/include --with-zstd-lib=$L > /fresh/configure.log 2>&1
make -j$J > /fresh/build.log 2>&1
make -j$J DESTDIR=/fresh/stage install > /fresh/install.log 2>&1
echo done > /fresh/exit
