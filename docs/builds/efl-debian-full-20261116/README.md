# Full Debian EFL attempt, 2026-11-16

User requests normal Debian EFL, preserving features and dependencies. The new
`profiles/sbuild/efl-debian.json` selects EFL 1.28.1-1+spe7. Its patch changes only:

- Cross-generator version comparisons ignore our packaging-only +spe suffix,
  retaining the exact underlying Debian version comparison.
- libefl-all-dev permits native Python (`python3:any`), as required for scripts.

Debian configure options, Build-Depends, development dependencies, install
manifests, hardening and symbol checks remain unchanged. The historical minimal
recipe is retained but no longer selected by the canonical EFL override.

Remote snapshot: `submissions/efl-debian-full-20261116-001/project`.
Service: `tabor-efl-debian-full`. Controller evidence:
`work/efl-debian-full-20261116-001-controller/`.

Patch dry-run against original cached Debian rules/control passed. Qualified
GCC14 compiler and patch-series preflights passed. The controller is submitted
and waiting for the existing desktop and font jobs; it then runs the normal
source preparation, Debian dependency audit and sbuild path for EFL, followed
by a separate native Architecture:all build including data/documentation.
The snapshot also includes the cache fix excluding per-job sbuild dummy debs.
One package lane, four compiler jobs; controller limited to 1 CPU/1 GiB.

At submission the broad run had 4 active jobs, 11 successful source builds,
3 failures and 62 queued items. Its vanilla EFL audit was blocked by
libgstreamer-plugins-base1.0-dev:powerpcspe. That is an observed missing
prerequisite, not necessarily the complete unsatisfied dependency set.

No new EFL binaries have been built or installed by this attempt yet. Matching
runtime/data packages, normal apt installation and physical client rendering
remain acceptance gates. Restoring features is not proof of the rendering cause.

## Separate dependency repair follow-up

The waiting first EFL controller was superseded before building by
`tabor-efl-debian-tools`, snapshot `submissions/efl-debian-tools-20261116-001/project`.
The main desktop queue remains untouched. The side job waits for desktop/font
workers and selects GStreamer core/base, GLib, introspection and full EFL, then
EFL Architecture:all separately.

Debian dependency-only packages `gcc-powerpc-linux-gnuspe` and
`binutils-powerpc-linux-gnuspe` now name the exact real qualified SDK dependency,
with appropriate Multi-Arch semantics. They do not supply a dummy compiler or
Fortran. Verified SDK compiler reports 14.2.0/powerpc-linux-gnuspe; a tiny object
is ELF32 big-endian PowerPC and contains SPE efdadd; all nine binutils aliases
resolve to actual Debian binutils. Both adapter debs pass payload inspection.
Evidence: `work/spe-debian-tool-identities-20261116-002/`.
Their build-host-only amd64 dependency is explicit; these are not target runtime
packages. First amd64-package attempt built but was not admitted because the
snapshot payload checker did not support that role; its evidence is retained.

A bounded Debian dependency audit is running in
`work/efl-tools-dependency-audit-20261116-001` to check the correction. Dependency
and sbuild acceptance are still pending. ALSA utilities remain blocked by FFTW's
Fortran/MPI requirements; the real card is registered but speaker playback has
not been tested. User requests quiet 15-minute intervals between build checks.

First 15-minute checkpoint: main cross wave 31 successful sources, 7 failures,
4 running and 38 queued. The side dependency audit completed: GLib is now
installable with the genuine SDK identity packages. GStreamer core now reports
rustc:powerpcspe, base plugins need the resulting libgstreamer1.0-dev, and full
introspection needs GLib GIR development outputs. Thus the tool identity blocker
is cleared at the dose boundary, not yet qualified by sbuild installation.

Inspected frozen GStreamer 1.26.2-2 Debian rules/control: Rust builds the target
PTP helper; this is not a native generator that can simply become rustc:native.
Debian excludes the helper on alpha/hppa/m68k/sh4, but powerpcspe is not excluded.
No feature-disable or dependency-removal patch was made. Full feature completion
still requires a genuine SPE Rust frontend/target runtime path or a separately
reviewed architecture port decision. ALSA FFTW similarly includes real Fortran
and MPI requirements; neither was silently removed.
