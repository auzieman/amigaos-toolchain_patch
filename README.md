# A1222 / SPE toolchain patches

## Progress checkpoint — 2026-11-16

See the [current build waves and target status](docs/builds/progress-checkpoint-20261116/README.md)
and [receipt inventory](docs/builds/progress-checkpoint-20261116/waves.json).
Physical Xorg/xterm and Enlightenment menus work; native EFL client rendering
remains unresolved. The dated checkpoint supersedes older status statements below.
This tag records progress, not a release-ready desktop or complete source export.


Development toolchain and Linux enablement for the A1222/Tabor P1022 e500v2.
This is the authoritative compiler/runtime/kernel patch project;
[Tabor Linux Forge](https://github.com/auzieman/tabor-linux-forge) consumes reviewed
exports to assemble the distribution.

## Current baseline

- Target: `powerpcspe` / `powerpc-linux-gnuspe`, ELF32 big endian, SPE GPR float.
- Required distribution compiler: **GCC14**, with Trixie-era glibc2.41 and kernel6.12.
- The GCC14 SPE thunk fix and full C++ rebuild/link/QEMU checks pass.
- A private QEMU SPE rounding-state correction passes all nine C ABI checks.
- GCC14 SDK/runtime packages and an apt-installed clean root are built;
  normal sbuild zlib passes; the broader GCC14 rebuild is now in progress.
- The next image milestone is a real apt/dpkg-managed Debian base with console,
  networking, apt and SSH; software X11/Enlightenment follow. 3D is deferred.
- Earlier GCC8 packages are preserved bootstrap evidence, not final GCC14 outputs.

See [the GCC14 checkpoint](docs/builds/gcc14-sdk-20261108/thunk-fix-20261112.md),
[active tasks](docs/task.md), and [publication review](docs/publication-readiness.md).
No release-ready SDK or complete workstation image is claimed.

## Contributor entry points

Start with [review status and prompts](docs/review-start.md).

Build policy: [Debian-first powerpcspe port](docs/debian-port-build-contract.md).

Default package/desktop skill: [Debian port build service](.agents/skills/tabor-debian-port/SKILL.md),
with a [reusable continuation prompt](.agents/prompts/debian-port.md).

Build entrypoint: [scripted Debian port cycle](docs/port-build-pipeline.md).

Current workflow: [frozen Debian sbuild roots, dependency audit and bounded parallel builds](docs/builds/debian-standard-builder-20261102/README.md).

For Steven: [Linux reference and AmigaOS4 engineering roadmap](docs/hyperion-roadmap.md).

Verified [compiler defaults and consumer retries](docs/builds/sdk-defaults-20261102/README.md).

Previous cross-build foundation: [real target development packages, UAPI registration and compiler tool lookup](docs/builds/managed-build-root-20261102/README.md).

Previous core build workflow: [VM132-directed fail-forward queue and retained results](docs/builds/core-queue-20261102/README.md).

Previous recording/build checkpoint: [kernel008 storage proof, live fractal/GL session and remaining Trixie root gates](docs/builds/boot-candidate-20261101/README.md).

Previous work: [normal Trixie bootstrap packages, libc packaging and disk-root prerequisites](docs/builds/trixie-bootstrap-20261101/README.md). The older BusyBox roots remain diagnostics, not an accepted Debian installation.

Current package/kernel increment: [package installation, 8GiB/SMP and GL readiness](docs/package-hardware-readiness.md).

Earlier software prerequisite slice: [source-built zlib/PNG/Pixman with QEMU runtime checks](docs/desktop-base.md).

Previous R730 increment: [tested shared SPE C++ runtime and pinned desktop sources](docs/desktop-foundation.md),
preparing the VM132-style E desktop. E now boots under software Xvfb; physical Xorg/Mesa/Radeon remain unvalidated.

## Historical development records

The dated records below describe earlier checkpoints; use the current baseline
and task log above for present acceptance.

Verified milestone (2026-10-30): the Debian 6.12.113-1 Tabor kernel completed
vmlinux/modules/dtbs cross-compilation. A separate minimal profile of the same
patched source booted on edge QEMU e500v2 with two CPUs and reached a static
PPC32 `/init`. See [boot evidence and recipe](docs/qemu-boot.md).
Selected SPE single/double additions also pass in a libc-free test; see
[minimal graphics and physical staging status](docs/minimal-e-gears.md).
Modern SPE/glibc ABI, physical A1222 boot and graphics remain unvalidated.
[Matched Mandelbrot demo](bench/README.md): identical images, three timed trials
per path, software FP versus explicit SPE (QEMU results only).
Proposed [E-Trixie live desktop follow-up](docs/e-trixie-follow-up.md) records
rescue rootfs, laptop appearance and SDL/GL testing goals.
The [minimal A1222 package plan](docs/minimal-package-plan.md) defines serial,
E, GL-test and optional Firefox increments with a single console login.

Active patch objective: [restore missing e500v2/SPE support and forward-port
A-EON/Tabor changes](docs/patch-set-plan.md), with separate compiler, libc,
kernel CPU and board series and independently verified acceptance.

Current priority is A1222/Tabor and its e500v2 SPE support, which the user reports
Steven and Trevor asked them to investigate. Other A-EON platforms and the
user-described Marhi board belong to the longer-term scope; their exact hardware
identities and requirements remain to establish. Do not expand the current
patch/build slice to those boards. Keep reusable toolchain machinery separate
from board-specific profiles so later support can be added deliberately.

Build execution uses constrained BKC lab-edge jobs and the prepared R730.
The [larger R730 rescue-image workflow](docs/r730-live-image.md) stages the
physical test before the VM132-inspired desktop. The intended first hardware test is a minimal USB/rescue
image after kernel and boot-wrapper validation. Record its userspace ABI
explicitly; boot acceptance is separate from modern SPE/glibc acceptance.

The [reinstalled R730](docs/r730-build-host.md) is now prepared as the larger
build workspace (2026-10-31): KVM x86 and PPC TCG shell smoke tests passed.
The larger image build and physical A1222 boot remain pending.

Modernize the A1222/Tabor e500v2/SPE toolchain and Linux userspace, with a
separate future AmigaOS SDK integration track. Development repository:
https://github.com/auzieman/amigaos-toolchain_patch . No Hyperion source imported. Collaboration interest was reported by
the user; no access, endorsement or SDK compatibility is inferred.

## First deliverable

Reproduce the vendor Linux 5.4-rc3 baseline and boot format through the existing
`tabor-linux-forge` board workbench, then forward-port its small board/DTS/audio
series to a pinned modern kernel. A kernel build uses a freestanding PowerPC
compiler and binutils; it does not validate a target glibc or SPE userspace ABI.
Do not make a modern glibc a prerequisite for this first kernel artifact.

## Toolchain deliverable

Maintain separate versioned patch series for binutils, GCC/libgcc/libstdc++ and
glibc. GCC's SPE target was removed in GCC 9; glibc removed its SPE support in
2.30. Establish a historical SPE reference compiler/runtime first, then select
and pin the modern port target after auditing the removal and supplied patches.
A simple reverse-apply of the removal is an investigation aid, not an accepted
forward-port. Generic PowerPC soft-float and hard-float SPE are separate ABI
choices, not interchangeable compiler switches.

Bootstrap order: binutils → bootstrap GCC → Linux UAPI headers → libc bootstrap /
libgcc stages as required → complete glibc → final GCC/C++ runtime → ABI tests.
Record the exact bootstrap recipe and sysroot; host glibc and target glibc are
independent. Keep kernel-only compiler acceptance separate from userspace.

## Acceptance sequence

1. Vendor baseline patch/config/DTS provenance and unchanged build evidence.
2. Pinned modern kernel build, correct board DTB/boot wrapper, then serial boot
   on the A1222. QEMU e500 is useful but does not emulate the complete board.
3. Modern SPE compiler/runtime: ELF attributes and instructions; float/double,
   varargs, libm/fenv, setjmp/longjmp, signals/ucontext, pthread/TLS, atomics,
   exceptions/unwinding and C++ interoperability against a reference sysroot.
4. Linux graphics: kernel DRM/firmware plus userspace libdrm/Mesa/EGL/OpenGL
   built for the selected ABI. Software rendering and real GPU rendering are
   separate checks; GPU model and LLVM/JIT requirements remain to establish.
5. AmigaOS SDK: determine host/target, object/ABI/runtime requirements and supplied
   source/licenses. Linux glibc is not automatically an AmigaOS C runtime. No
   AmigaOS kernel build acceptance is possible before source/tool contracts exist.

See docs/feasibility.md, docs/intake.json and docs/task.md. Existing board source
remains owned by the separate Tabor workbench. This project stores references
and hashes, not a duplicate SDK, disk image or vendor code dump.

## Project workflows

Project-owned skills live under `.agents/skills/`:
`tabor-debian-port`, `tabor-source-intake`, `tabor-kernel-build`, and `tabor-spe-forward-port`.
Reusable intake, baseline-build, kernel-forward-port and SPE-forward-port prompts
live in `.agents/prompts/`. These are discovered when working in this project;
no global agent configuration was changed.

The executable kernel path is documented in [kernel builds](docs/kernel-build.md):
`docker/Dockerfile.kernel` starts `scripts/kernel-build.py`, using the exact
vendor profile in `profiles/kernel-vendor-5.4-rc3.json`. The runner verifies
source revision and input hashes, exports committed source into fresh storage,
applies ordered patches and invokes configuration/build steps. It records
logs, compiler/package versions, configuration and output hashes, including a
failure receipt. It neither fetches nor patches GCC/glibc yet; their restoration
series remain empty until qualified source patches are available.

Validation: three real-Git fixture tests cover preparation/source isolation,
input-hash rejection, patch conflicts and refusal to reuse output storage.
All three skills pass the skill-creator validator. The tooling Docker image
and full vendor kernel have not yet been built with this new runner.

Deferred test environment: [Kyvos / AmigaOS provisioning](docs/future-amigaos-provisioning.md). This is separate from A1222/SPE validation and is not required for the current kernel baseline.

Manufacturer references: [Freescale/NXP P1022 source intake](docs/vendor-source-intake.md). Nine historical vendor repositories are now retained under ignored sources/vendor, pinned in profiles/vendor-sources.lock.json; this is not yet a complete SDK dependency closure.

## Debian iteration lane

The active modern targets are Debian trixie Linux **6.12.113-1** and glibc
**2.41-12+deb13u4**. `profiles/debian-trixie.lock.json` fixes source-package
filenames, origins and SHA256 values. Run `scripts/fetch-debian-sources.py` to
populate/check the archive cache, then `scripts/submit-debian-iteration.py` for
the BKC CLI/core job. Each component/run gets a new source extraction with
Debian patches followed by the ordered local series; source/object trees are
never reused across iterations. See [iteration details](docs/debian-iterations.md).
