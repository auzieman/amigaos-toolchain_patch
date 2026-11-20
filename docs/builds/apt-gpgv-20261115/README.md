# Apt verifier selection repair

The frozen apt 3.0.3 packaging allows gpgv on powerpcspe and declares the
pkg.apt.nosqv build profile. Its debian/rules selected the binary dependency
solely from /usr/bin/sqv on the build machine, while CMake independently detected
that executable. The existing target apt therefore depended on unavailable sqv.

The patch honors pkg.apt.nosqv in both places: CMake receives
SQV_EXECUTABLE-NOTFOUND and dh_gencontrol selects gpgv. Other profiles retain
upstream behavior. Signature checking is preserved. Version 3.0.3+spe1 makes
the changed package distinguishable from the previous build.

Server: /srv/data1/tabor-build/linux-live-001
- submissions/apt-gpgv-20261115-001/project: pinned build snapshot
- work/apt-gpgv-profile-check-20261115-001: patch application and actual Make
  expansion checks passed for nosqv and default profiles
- work/apt-gpgv-20261115-001: dependency audit passed; build submitted
- work/apt-install-check-20261115-001: chained private archive and normal
  installation; target apt update/check and tampered-signature rejection checks

The existing stage1 systemd library repository remains an explicitly recorded
bootstrap input. No boot acceptance or full systemd rebuild is claimed.

Separate priority-base result: initramfs-tools configured; OpenSSH server
configuration failed with target SIGILL (exit 132). That runtime defect remains
open and is not an apt dependency problem.

## Runtime findings

The corrected apt 3.0.3+spe1 package built with `Depends: gpgv` and entered
signed snapshot `apt-20261115-002`. Normal mmdebstrap installed it; target apt
installed `less`. The tampered-signature negative test exposed a separate
`libgpg-error` fatal `sizeof lock obj` failure in target gpgv. This means the
signed-update acceptance gate has **not** passed.

The original `libgpg-error` cross-generated public header contained `_priv[0]`,
although the compiler reports a 24-byte SPE `pthread_mutex_t`. Its generator
uses `mawk int("0x...")`, which returns zero on this host. A portable hex parser
now generates 24 bytes for SPE and 40 for native x86. A real Debian quilt
source and rebuild are underway, followed by the affected `libgcrypt20`
consumer. These remain pending until package artifacts and target signature
checks pass.

SSH failure was independent: ucf clears `QEMU_CPU`, so its subprocess ran
under QEMU's default 750 CPU and hit SIGILL. A private static QEMU user emulator
with e500v2 as default was built from pinned v10.0.13 and the existing qualified
SPE rounding patch. Using a temporary binfmt registration, target dpkg
configured openssh-server successfully and generated three host keys. The
registration was removed after the test. The previously opened QEMU rescue
console was not modified.
