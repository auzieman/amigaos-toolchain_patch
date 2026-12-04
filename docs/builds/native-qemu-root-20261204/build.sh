#!/bin/sh
# Native powerpcspe build root under QEMU user emulation (2026-12-04), no host changes.
# A private user namespace (full subuid map) mounts its own binfmt_misc (Linux >= 6.7) and registers the
# qualified tabor-qemu-spe 10.0.13+spe1 (SPE rounding fix, e500v2 default CPU) for ppc32 big-endian ELF.
# The host's qemu-ppc binfmt entry (system QEMU, no SPE default) is untouched and not visible inside.
# mmdebstrap --mode=root then runs inside that namespace (--skip=check/qemu: it has no powerpcspe->qemu name;
# the private binfmt entry is the emulator): every powerpcspe binary (dpkg, maintainer scripts,
# later gcc-14 and dpkg-buildpackage) executes natively-emulated, as on the A1222.
# apt view = the board's own: snapshot.debian.org arch:all at the board's date, the board's repos mirrored into
# <workdir>/board-repos (tabor-ready-built = glibc, target binutils, ...; tabor-archive; desktop overlay; runtime
# waves; hashes in inputs.sha256), the cumulative powerpcspe archive the lanes verify, the lane repo (make, ...)
# and the native gcc-14 packages. (A lane run's ready-built view is not enough: it carries the amd64 cross shim
# binutils-powerpc-linux-gnuspe, not the target one.)
# Usage (as owner): build.sh <workdir>   (workdir owned by owner, board repos already in <workdir>/board-repos)
set -eu
W=$1
QEMU=/srv/data1/tabor-build/linux-live-001/work/qemu-spe-cross-package-20261116-001/root/usr/lib/tabor-qemu-spe/qemu-ppc
ARCHIVE=/srv/data1/tabor-build/linux-live-001/archive/snapshots/cumulative-20261127-005
LANE=/srv/data1/tabor-lanes/repo
NATIVE=/srv/data1/tabor-build/linux-live-001/work/gcc14-native-packages-20261204/004
B=$W/board-repos
SNAP=20261102T220000Z
mkdir -p "$W/repos/gcc-native"
find "$W/repos/gcc-native" -maxdepth 1 -name '*.deb' -delete     # exactly the $NATIVE set, no earlier version
cp "$NATIVE"/*.deb "$W/repos/gcc-native/"
rm -f "$W/repos/gcc-native"/tabor-spe-gcc-14-base_*.deb     # build-root identity for cross lanes; here the real gcc-14-base
# Kernel UAPI headers with the powerpc-linux-gnuspe/asm links (the lanes' cross-core linux-libc-dev). Debian's arch:all
# 6.12.107-1 from the snapshot only links Debian's triplets (asm/errno.h missing natively), and the cumulative
# archive's 6.12.115-2 loses to it there (NotAutomatic, priority 1).
cp /srv/data1/tabor-lanes/known-good/cross-core/linux-libc-dev_6.12.115-2+spe1_all.deb "$W/repos/gcc-native/"
(cd "$W/repos/gcc-native" && apt-ftparchive packages . > Packages)
{
  echo "deb [trusted=yes check-valid-until=no arch=all] https://snapshot.debian.org/archive/debian/$SNAP trixie main"
  echo "deb [trusted=yes arch=powerpcspe] file:$ARCHIVE tabor-trixie main"
  echo "deb [trusted=yes arch=powerpcspe] file:$B/srv/tabor-archive tabor-trixie main"
  for r in srv/tabor-ready-built srv/tabor-desktop-overlay opt/tabor-runtime-wave-002 opt/tabor-runtime-wave-pulse; do
    echo "deb [trusted=yes] file:$B/$r ./"
  done
  echo "deb [trusted=yes] file:$LANE tabor-lane main"
  echo "deb [trusted=yes] file:$W/repos/gcc-native ./"
} > "$W/sources.list"
P="$ARCHIVE/dists/tabor-trixie/main/binary-powerpcspe/Packages $B/srv/tabor-archive/dists/tabor-trixie/main/binary-powerpcspe/Packages
   $B/srv/tabor-ready-built/Packages $B/srv/tabor-desktop-overlay/Packages $B/opt/tabor-runtime-wave-002/Packages
   $B/opt/tabor-runtime-wave-pulse/Packages"
sha256sum "$QEMU" $P "$LANE/dists/tabor-lane/Release" "$W/repos/gcc-native/Packages" "$W/sources.list" > "$W/inputs.sha256"
INCLUDE=${INCLUDE:-build-essential,gcc-14,g++-14,cpp-14,gfortran-14,make,dpkg-dev,libc6-dev,fakeroot,debhelper,file,less}
# mmdebstrap selects Essential: yes only from the named suite (?archive/?codename tabor-trixie); flat repos have
# no suite, so libc-bin (ldconfig, ready-built) was skipped and dpkg refused to run. Name the Essential set from
# every powerpcspe repo of the view explicitly (variant custom), plus apt.
ESSENTIAL=$(cat $P | awk '/^Package:/{p=$2} /^Essential: yes/{print p}' | sort -u | paste -sd,)
INCLUDE=$ESSENTIAL,apt,$INCLUDE
echo "$INCLUDE" > "$W/include.txt"
exec unshare --map-auto --map-root-user --mount --pid --fork sh -eu -c '
  mount -t binfmt_misc binfmt_misc /proc/sys/fs/binfmt_misc
  printf ":tabor-spe:M::\\x7fELF\\x01\\x02\\x01\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x02\\x00\\x14:\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\x00\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xfe\\xff\\xff:%s:POCF\n" "$1" \
    > /proc/sys/fs/binfmt_misc/register
  mount -t proc proc /proc
  mmdebstrap --mode=root --variant=custom --skip=check/qemu --hook-dir=/usr/share/mmdebstrap/hooks/file-mirror-automount \
    --architectures=powerpcspe --include="$3" --aptopt="Acquire::Check-Valid-Until \"false\"" \
    tabor-trixie "$2/root" - < "$2/sources.list"
' sh "$QEMU" "$W" "$INCLUDE" > "$W/mmdebstrap.log" 2>&1
