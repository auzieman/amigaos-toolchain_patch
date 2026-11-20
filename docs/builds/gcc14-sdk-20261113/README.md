# GCC14 SDK migration — 2026-11-13

The remaining directed-rounding failure is reproduced by the installed Debian
QEMU 10.0.13 and resolved by a private upstream v10.0.13 build with the retained
[rounding patch](rounding.patch). SPEFSCR writes now update the SoftFloat
rounding mode used by SPE arithmetic. No probe expectation was weakened.
The system QEMU and physical A1222 were not modified.

The same staged GCC14 binaries pass all nine C ABI and four C++ checks:
[results](qualification.json), [C log](spe-abi.log), [C++ log](spe-cxx.log).
The exact upstream commit is recorded in [intake](intake.json).
Private R730 source/build: `work/qemu-spe-rounding-20261113-001`;
4 CPUs/6 GiB, native amd64 build of `ppc-linux-user` only.
This is a targeted emulator correction, not full QEMU upstream qualification.

`scripts/package-gcc14-sdk.py` assembles the recorded compiler into
`tabor-spe-toolchain_14.2.0+spe1_amd64.deb`, preserving licenses, recording
payload hashes and removing prefix-bound libtool archives. It supplies native
cross-binutils lookup links and checks compiler relocation. This is bootstrap
assembly of compiled output, not a new Debian gcc-14 source-package build.
The package contains the development sysroot; target runtime package installation
is separate. R730 output: `work/gcc14-sdk-package-20261113-001`.

Both probes were recompiled using the relocated packaged payload. C and C++
compile/link/runtime checks pass with the corrected private QEMU. SDK candidate
SHA256: `72fc3eeb0d0121119acd5a8c183058fa56d2252e04f1d969307e8ef283ce342e`.

The shared-root installer now takes explicit SDK, parent-root and base-lock
inputs rather than hardcoding GCC8. The GCC14 candidate lock preserves the
frozen native Debian, kernel/UAPI and glibc baseline. Old roots, SDKs and caches
remain intact. The installer uses normal apt/dpkg in an isolated namespace,
then publishes the SDK read-only. Root install/consumer acceptance and genuine
target runtime packages remain required before restarting the broad queue.
No package-count, final image, hardware or full SDK promotion is claimed here.

## Package and installed-root results

The SDK [package receipt](sdk-package.json) and
[relocation checks](relocation-qualification.json) are retained. The new
[root receipt](shared-root.json) records apt/dpkg installation, a read-only
shared SDK and the GCC14 candidate baseline lock. The same sbuild UID/GID
namespace compiled C/C++ using the installed driver's default sysroot;
[both resulting binaries passed](namespace-qualification.json) under the
corrected QEMU. The actual A1222 was not accessed.

Four genuine GCC14 [runtime/development provider packages](runtime-packages.json)
and [cross-build-essential 1.0+spe8](cross-core.json) are built. Providers are
explicit bootstrap-only inputs, not final target-archive packages. Debhelper
resolved shared-library dependencies from the real payloads and explicit libc
bootstrap shlibs; stripped/dwz changes are disabled to preserve compiled bytes.
Earlier three-library payload comparisons matched the compiler output hashes.

The SDK compiler policy now records its passed probe/installed-root qualification;
normal sbuild consumer acceptance remains separately pending. The first consumer
is `profiles/sbuild/gcc14-zlib-qualification.json`, R730
`work/gcc14-zlib-sbuild-20261113-001`. It selects the new SDK, clean root, four
runtime providers and cross-build essential, retaining other pinned historical
libraries only as explicit bootstrap inputs. Their presence does not make them
final GCC14 builds. The broad package queue has not restarted.

Migration retries retained their errors: inaccessible private repository parent
in a mapped namespace; missing SPE-prefixed native binutils tool alias; and
missing loader shlibs metadata. The corrected root uses an externally traversable
repository without widening private directory permissions. The migration scripts
preserve existing roots/cache and do not disable dependency checks.

## Consumer acceptance and broad restart

First standard zlib build exposed missing public SPE binutils command aliases.
The SDK's GCC-internal tool links were insufficient for Debian makefiles calling
`powerpc-linux-gnuspe-ar` on PATH. SDK `14.2.0+spe2` supplies those aliases;
compiler and cc1 hashes are unchanged. The second clean root and updated
cross-build-essential `1.0+spe9` select that exact SDK. Retained receipts:
[SDK2](sdk-package-002.json), [root4](shared-root-004.json),
[core3](cross-core-003.json).

The second standard sbuild zlib attempt passes and produces five packages with
GCC14/exact-SDK provenance: [receipt](zlib-sbuild.json),
[payload inspection](zlib-payload-inspection.json). This is package-build/ELF
acceptance, not target installation or zlib runtime acceptance.

Compiler policy records SDK and sbuild-consumer qualification as passed.
The shared `libx11.json` foundation selects the new root, SDK and runtime/core
packages for queue workers. Source preparation now uses that reviewed root and
lock instead of a hardcoded historical root. Older non-runtime library outputs
remain explicit bootstrap dependencies; final distribution acceptance still
requires the selected GCC14 rebuilds and a normally installed/tested root.

The reviewed 200-source boot-media/workstation plan was submitted as
`work/port-gcc14-boot-media-20261113-001`, unit `tabor-port-pipeline`, using
retained frozen native index evidence. Four dependency-ready workers maximum,
each limited to 4 CPUs/6 GiB. Submission is not completion; the controller
retains source-preparation, Debian dependency audit, build and fallout receipts.
GCC8 compilation remains prohibited; previous SDKs, artifacts and roots remain.

## Native-cache lock correction

Run001 stopped before package workers: native cache validation compared the
unchanged authenticated native index receipt with the new target GCC14 lock.
The strict hash check correctly rejected that mismatch. The shared defaults
now explicitly retain `native_archive_lock` for native archive validation,
while `base_lock` continues to select the GCC14 target/root foundation.
The cache validator and its hash requirements are unchanged. Run002 is
`port-gcc14-boot-media-20261113-002`; prior failure evidence is retained.

## Installed development-header visibility

Run002's libXt, libcap2 and slang2 failures share missing X11/PAM/PNG headers.
Their apt logs confirm x11proto-dev, libpam0g-dev and libpng-dev were installed.
The SDK driver's private bootstrap sysroot hides ordinary root development
headers. The batch was stopped to avoid repeating this shared configuration
failure. SDK spe3 supplies Debian-facing gcc/g++/cpp wrappers with --sysroot=/;
raw SDK drivers remain available for explicit private-sysroot reference checks.
No dependency checks are disabled and no consumer package header workaround is
introduced. Requalification must cover the previously failing consumers before
the broad queue resumes; zlib alone did not cover this boundary.

The unchanged libcap2 source now builds successfully with the sysroot correction:
[retry receipt](libcap2-header-retry.json). Slang2/libXt retries are separate
acceptance checks and must be inspected before broad resubmission. Native-cache
recovery tests pass on the R730 (the local Flatpak and host Python lack python-debian).

All three unchanged consumers pass with SDK spe3:
[libXt](libxt-header-retry.json), [libcap2](libcap2-header-retry.json),
[slang2](slang2-header-retry.json). These cover X11, PAM and PNG development
headers/libraries from apt-installed root packages. SDK/compiler policy and
shared defaults now select that qualified SDK/root/core, keeping native archive
validation on its original frozen index lock. Broad run003 is submitted as
`port-gcc14-boot-media-20261113-003`; earlier stopped runs remain retained.
