# Debian Rust SPE cross support, 2026-11-16

The frozen Rust 1.85.1 source already defines powerpc-unknown-linux-gnuspe.
Installed exact native Debian rustc/cargo/rust-src version
1.85.1+dfsg1-1+deb13u1 on the builder. Built the SPE standard library offline
using those sources and the authenticated cached source's vendor crates,
RUSTC_BOOTSTRAP=1 cargo -Zbuild-std=std,panic_abort, target CPU e500, and the
qualified GCC14 SPE5 linker. No Rust/LLVM compiler fork or feature removal.

Remote work: work/rust-spe-std-20261116-001. Package output:
work/rust-spe-cross-package-20261116-001. Recipes are retained under
packaging/rust-spe-cross. The source extraction verifies DSC archive checksums;
its GPG signature was not independently verified by dpkg-source (cached intake
uses authenticated Debian metadata). The first probe launch had a quoting error,
then found that Debian rust-src omits vendor crates; both were corrected before
compilation, with logs retained. The frozen source supplies offline vendor data.

The packaged cross sysroot compiled the qualification executable, SHA256
0c7543c8b62e37155281852a47669b0ed2bed58b9b65280be4e787caa218427f.
Copied those exact bytes to the physical A1222 and ran with a 30-second timeout:

    PASS: SPE float/double, C libm ABI, formatting, allocation, threads, atomics, unwind

An earlier simple probe printed SPE Rust std: 3.75. Inspected all 106 ELF object
members in the 21 rlibs: ELF32, big endian, PowerPC. This qualifies the tested
compiler/std path; it is not an exhaustive Rust ecosystem acceptance test.

Real build-host package tabor-rust-spe-cross_1.85.1+spe1_all.deb contains those
cross standard-library archives and powerpc-linux-gnuspe-rustc wrapper, with
exact native Rust and qualified SPE GCC dependencies. It is not a native Rust
compiler for the board. Payload SHA256:
5c8727056914a2ba237fe75db2aa4506012356c0f5517c992dc83c105312300d.

GStreamer recipe now uses rustc:native and this cross support, explicitly selects
its Rust compiler in a Meson cross file, and fixes the hard-coded native GCC and
pkg-config calls for gst-codec-info. PTP, GIR and all Debian runtime features
remain enabled. Debian version remains 1.26.2-2 for Multi-Arch coinstallation.
Patch applies cleanly to original Debian source; sbuild remains the integration
gate. Canonical override is profiles/sbuild/gstreamer-spe.json.

Side pipeline tabor-efl-rust-full started in its own bounded lane (4 compiler
jobs, normal 6GiB worker limit) alongside the unchanged four-lane main queue.
Snapshot: submissions/efl-rust-full-20261116-001/project. It supersedes the prior
waiting EFL side controller before that controller built anything. Plan includes
GLib, introspection, GStreamer core/base and full EFL, then EFL data separately.
No GStreamer/EFL success or rendering fix is claimed yet.

## Installed runtime wave

36 previously missing reference runtime packages from accepted main-queue
receipts were SHA-verified and installed normally through APT on the A1222.
Local trusted file archive contains only the verified wave; no global APT trust
change. Evidence /opt/tabor-runtime-wave-002/{ready.txt,blocked.txt,install.log,
dpkg-audit.log,apt-check.log}. man-db remains blocked by missing dependencies.
DPKG audit and APT check pass. Restarted tabor-e-test; it and the fresh
`tabor-wave002-xterm` service are active. No EFL rendering improvement asserted.

## Cross-wrapper follow-up

The first side run found two concrete failures: the compact new EFL/GStreamer
specs lacked uapi_version/source fields required by prepare-only; GLib configured
with Debian's actual cross-exe-wrapper but could not find qemu-powerpcspe. Added
explicit pinned source/UAPI fields. No EFL/GStreamer compile had occurred yet.

Reused retained static QEMU10.0.13 SPE rounding/default-CPU build (source commit
98f88efe8f07067667b8d9b1a5ce9551d34036c1, emulator SHA256
978c329d6f084705550efd31c0c8127d7510fa97b39670bde9225850820f533e).
It passes the same Rust qualification under emulation with the qualified SDK
runtime paths. Packaged as native amd64 tabor-qemu-spe with qemu-powerpcspe wrapper
and explicit e500v2; system QEMU untouched. Its native ELF payload is inspected.

Corrected architecture-properties' cross-exe-wrapper dependency for SPE to the
real emulator package; native-architecture still satisfies native installation.
This supplies the emulator centrally through Debian dependencies, rather than
turning off GIR or adding environment workarounds to each consumer. This user
request for ordinary full Debian builds requires the package-supported emulator
execution used by GIR/configure; execution is now explicit and recorded.

Snapshot efl-wrapper-full-20261116-001 uses existing canonical native-provider
receipt/inspection support in the three build scripts. It builds the corrected
architecture-properties prerequisite first, then retries GLib/GStreamer/full
EFL and EFL data. Service tabor-efl-wrapper-full; main queue untouched. Integration
acceptance remains pending. Old failed source/build receipts are retained.
