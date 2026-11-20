## 2026-11-15 — Netinstall prerequisite batches007/008 submitted

Completed chain006 reused qualified libc, OpenSSH, PAM, apt/dpkg, networking and
other base producers. Source-level full-build blockers are distinct from selected
binary install closure; no image acceptance yet.

Round007 running with79 existing registered netinstall/prerequisite sources.
Adds storage producers kronosnet/libqb/net-snmp/libnl3/lksctp-tools/nspr/nss and
codec producers libavif/aom/cjson/dav1d/libyuv/svt-av1 to active prerequisite work.
QRencode source patch honors nocheck: SDL dependency applies only when tests are
selected, --without-tests under nocheck and --with-tests otherwise. Verified
against upstream configure.ac (SDL only inside test block), exact original
Debian control/rules, git apply --check and both Make expansions. Normal library
and command outputs retained. libftdi still needs Boost headers for FTDIPP even
without tests; no misleading test-only fix submitted there.

Frozen authenticated intake completed for pacemaker3.0.0-2, libheif1.23.6-2~deb13u1,
libimagequant2.18.0-1, tiff4.7.0-3+deb13u3. Pinned archive hashes checked; original
Debian control/copyright inspected and per-file notices retained unchanged.
New sources registered only in fresh008 remote snapshot, not mutated running007.
83-source008 is queued after007; netinstall009 recheck follows if008 adds accepted
packages. Four dependency-ready workers maximum, each4CPU/6GiB; controller1CPU/1GiB.
Unchanged deterministic failures remain held; no infinite retry loop.

Deeper GIR blocker: built gobject-introspection depends on genuine
binutils-powerpc-linux-gnuspe:any and gcc-powerpc-linux-gnuspe packages; qualified
SDK package lacks those dependency identities. Do not invent installed metadata
or blindly patch consumers. Review compiler adapter packaging/provenance next.
Boost/MPI and further codec/storage producers remain unresolved where Debian
metadata says blocked; submission is not successful compilation.

Remote active project: submissions/netinstall-producers-20261115-007/project.
Queued project: submissions/netinstall-producers-20261115-008/project.
Controller receipt: work/netinstall-producer-chain-20261115-008/receipt.json.
Intake evidence: work/netinstall-producer-intake-007 and netinstall-producer-cache-007.
Local submitted artifact copies are in docs/builds/netinstall-producers-20261115;
local older foundation defaults deliberately not copied over qualified remote SPE6/root009.
