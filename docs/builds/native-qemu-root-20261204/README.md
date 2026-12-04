# Native powerpcspe build root under QEMU (2026-12-04)

`build.sh <workdir>` makes a Debian powerpcspe root with mmdebstrap inside a private user namespace whose own
binfmt_misc maps ppc32 big-endian ELF to tabor-qemu-spe 10.0.13+spe1 (e500v2, SPE rounding fix). The R730's host
binfmt (system qemu-ppc) and mounts are untouched. `enter.sh <workdir> <cmd...>` runs a command inside it.
Work dir used: `/srv/data1/tabor-build/linux-live-001/work/native-qemu-root-20261204-001` (board repos mirrored in
`board-repos/`, Packages hashes in `inputs.sha256`).

## What it contains
build-essential 12.12, gcc/g++ 4:14.2.0-1 (gcc-defaults, adapted for powerpcspe), gcc-14/g++-14/gfortran-14
14.2.0+spe5.3 (tabor-gcc14-native), make 4.4.1-2, dpkg-dev 1.22.22, debhelper 13.24.2, dwz 0.15-1+b1,
linux-libc-dev 6.12.115-2+spe1, file 1:5.46-5 (target-endian magic.mgc). Build time ~280 s.

## Proof
- Inside: `uname -m` ppc, `dpkg --print-architecture` powerpcspe; a C test compiles and prints the right values.
- Native `dpkg-buildpackage -b` of rpcsvc-proto 1.4.3-1: exit 0 in ~6 min (emulated, parallel=8). Same file list
  and modes as the lane's cross build; `Depends: libc6 (>= 2.41)` as the cross build; native rpcgen has no
  classic-FPU instructions and generates correct headers.

## Gaps found on the way (each fixed at its source)
- mmdebstrap: no powerpcspe->qemu name (`--skip=check/qemu`); Essential packages only from the named suite
  (explicit Essential set, variant custom).
- The lanes' ready-built view carries the amd64 cross shim of binutils-powerpc-linux-gnuspe: the root uses the
  board's own repos.
- Board packages installed by hand and in no repo: rpcsvc-proto, linux-libc-dev 6.12.113-1+tabor1 (lane builds /
  cross-core now supply them).
- gcc-defaults lacked powerpcspe (BlackKnightController adaptations/gcc-defaults); dwz unbuilt (lane).
- file: magic.mgc little-endian on powerpcspe, so libmagic saw every binary as data and native dh_shlibdeps found no
  ELF (adaptations/file).
