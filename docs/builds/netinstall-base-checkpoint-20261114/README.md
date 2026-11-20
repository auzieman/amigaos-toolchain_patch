# Base installation checkpoint, 2026-11-14

The signed archive snapshot base-20261114-004 contains 808 packages selected
from 189 qualified whole-source build receipts plus authenticated unmodified
Debian Architecture:all packages. It is available through archive/current.
History and earlier snapshots remain intact; immutable shared payload objects
avoid duplicating identical package bytes between snapshots.

Normal mmdebstrap attempt006 reached Essential dependency resolution. The
previous libssl3t64 failure is absent after the GCC14 runtime package-name
correction. It still fails before package configuration: libsystemd0/libudev1
and the PAM/capability-library closure are not yet installable. No installed
Debian base, QEMU base boot, or netinstall image is accepted at this checkpoint.

The retained runtime execution evidence checks newly compiled C/C++ against
the GCC14 glibc/runtime libraries in a diagnostic extraction, not an apt-installed
root. The second runtime packaging receipt adds versioned aliases for earlier
build-root package names while retaining identical qualified library payloads.

Storage builds passed: LVM2 10 debs and 3 udebs, cryptsetup 9 and 2, util-linux
32 and 8; NSS produced five debs. The explicit local LVM profile omits only
the separate cluster daemon package; its default full recipe remains available.

Outstanding work is recorded in docs/task.md and the active/queued controller
receipts. Debian apt, not the artifact count, determines the installation gate.

The existing normal GCC14 PAM build was reused during auth001. The capability
library was excluded solely by a profile mismatch in final archive selection:
its successful nopython build produced the C library, tools and dev packages.
Frozen Debian control/rules explicitly gate only Python build dependencies,
bindings configuration and python3-cap-ng under nopython. The base recipe now
selects that supported profile; it does not pretend Python bindings exist.
A later workstation request must build those bindings once Python headers exist.

Jemalloc5.3.0-3 and rtmpdump2.4+20151223.gitfa8646d.1-2 were cached from the
frozen authenticated Sources metadata, with original copyright reviewed:
jemalloc BSD notices (including its ancillary BSD files), rtmpdump GPL2+ and
librtmp LGPL2.1+. Original notices remain unchanged. These are actual nghttp2
and curl dependency producers, not an expansion into optional desktop scope.
Normal bounded GCC14 sbuild jobs were started in port-base-init003; submissions
are not successful build results.

Snapshot005 subsequently passed signing with 813 packages and is now current.
It additionally admits the verified existing libcap-ng C outputs under the
selected nopython base profile. Actual normal mmdebstrap attempt007 no longer
reports libssl3t64 or libcap-ng0 as unmet; it still stops at systemd/udev and PAM
installability. No package configuration or installed-root boot has completed.
