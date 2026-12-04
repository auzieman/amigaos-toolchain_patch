#!/bin/sh
# Run a command inside the native powerpcspe build root (build.sh output), as root of a private user namespace
# whose own binfmt_misc maps ppc32 big-endian ELF to tabor-qemu-spe (e500v2). Host binfmt and mounts untouched.
# Usage (as owner): enter.sh <workdir> <command...>     e.g. enter.sh $W sh -c 'gcc-14 --version'
set -eu
W=$1; shift
QEMU=/srv/data1/tabor-build/linux-live-001/work/qemu-spe-cross-package-20261116-001/root/usr/lib/tabor-qemu-spe/qemu-ppc
exec unshare --map-auto --map-root-user --mount --pid --fork sh -eu -c '
  q=$1; r=$2; shift 2
  mount -t binfmt_misc binfmt_misc /proc/sys/fs/binfmt_misc
  printf ":tabor-spe:M::\\x7fELF\\x01\\x02\\x01\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x00\\x02\\x00\\x14:\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\x00\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xff\\xfe\\xff\\xff:%s:POCF\n" "$q" \
    > /proc/sys/fs/binfmt_misc/register
  mount -t proc proc "$r/proc"
  mount --rbind /dev "$r/dev"
  mount -t tmpfs tmpfs "$r/tmp"
  exec /usr/sbin/chroot "$r" /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LC_ALL=C.UTF-8 "$@"
' sh "$QEMU" "$W/root" "$@"
