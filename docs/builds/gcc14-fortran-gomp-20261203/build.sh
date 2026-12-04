#!/bin/sh
# Stage 1 of the native-toolchain plan (2026-12-03): the +spe5 cross compiler again, from the same source
# with Fortran and libgomp. +spe5 provenance (gcc14-zero-regs-20261113-001 receipt): gcc14-spe-port-20261107-001/modern
# with gcc/config/powerpcspe/powerpcspe.cc overlaid from gcc14-zero-regs-20261113-001 (0020-spe-zero-call-used-regs).
# NOT gcc14-spe-patch-replay-016: that tree predates the vector-cost fix and ICEs in rs6000_finish_cost building
# libgcc (run gcc14-fortran-gomp-20261203-001). The SDK build (gcc14-sdk-20261108) used --enable-languages=c,c++ --disable-libgomp; nothing
# else changes. Outputs: a cross gfortran plus target libgomp/libgfortran for packaging, and the build
# compiler a Canadian cross needs for the native (host=powerpc-linux-gnuspe) gcc-14.
# Inputs read-only: /work/modern (source), /sdk-sysroot (the +spe5 SDK sysroot: glibc + kernel headers).
set -eu
J=${J:-16}
mkdir -p /fresh/obj /fresh/stage
cp -a /sdk-sysroot /fresh/sysroot
cd /fresh/obj
/work/modern/configure --target=powerpc-linux-gnuspe --prefix=/opt/tabor-gcc14-candidate \
  --with-sysroot=/opt/tabor-gcc14-candidate/sysroot --with-build-sysroot=/fresh/sysroot \
  --enable-languages=c,c++,fortran --disable-bootstrap --disable-multilib --disable-nls --enable-shared \
  --enable-threads=posix --disable-libsanitizer --disable-libquadmath --enable-libgomp \
  --enable-checking=release --with-cpu=8548 --with-long-double-128 --enable-e500-double \
  --with-as=/usr/bin/powerpc-linux-gnu-as --with-ld=/usr/bin/powerpc-linux-gnu-ld > /fresh/configure.log 2>&1
T="AR_FOR_TARGET=/usr/bin/powerpc-linux-gnu-ar RANLIB_FOR_TARGET=/usr/bin/powerpc-linux-gnu-ranlib NM_FOR_TARGET=/usr/bin/powerpc-linux-gnu-nm"
make -j$J $T all-gcc all-target-libgcc all-target-libstdc++-v3 all-target-libatomic all-target-libgomp all-target-libgfortran > /fresh/build.log 2>&1
make -j$J $T DESTDIR=/fresh/stage install-gcc install-target-libgcc install-target-libstdc++-v3 install-target-libatomic \
  install-target-libgomp install-target-libgfortran > /fresh/install.log 2>&1
cp -a /fresh/sysroot /fresh/stage/opt/tabor-gcc14-candidate/sysroot
echo done > /fresh/exit
