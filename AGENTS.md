Tabor SPE toolchain development project. Read README.md and docs/task.md before changes. Keep Linux target, host tools and AmigaOS target ABIs separate. Preserve upstream license notices; vendor sample availability is not permission to relicense. Never import unreleased Hyperion source into a public repository. Pin exact source revisions and patch hashes before builds. Use isolated constrained lab jobs; retain source/toolchain/config/artifact hashes and logs. Build, emulator execution and real A1222 boot are separate acceptance gates. Do not overwrite existing Tabor sources, images or SDKs. No automatic remote publication or deployment.

Current user direction: GCC14 is required for all new target compilation and
final target runtimes/packages. Earlier GCC8 locks and receipts are historical
bootstrap evidence; do not resume them as the distribution foundation. Consult
profiles/compiler-policy.json and docs/task.md before any build submission.

Public-source preparation: read docs/publication-readiness.md and
.agents/prompts/publication-review.md. Preserve source/component notices. Do not
commit passwords, private keys, tokens, password hashes or machine-local account
configuration. Inject authentication outside version control; redact diagnostic
reports before display or publication. Repository visibility/history changes and
publication require the user's explicit authorization; preparation is not release
acceptance. Include relevant .agents skills/prompts with reviewed exports.

Project workflows: use .agents/skills/tabor-debian-port for ongoing Debian package/desktop work; tabor-source-intake, tabor-kernel-build and tabor-spe-forward-port cover source qualification, board/kernel builds and compiler/runtime defects respectively. Reusable task starters live in .agents/prompts. Read only the skill for the current slice. docs/kernel-build.md owns the executable kernel recipe.

Write reviewable commit bodies per CONTRIBUTING.md: motivation, concrete change, validation/evidence and remaining limits. Keep docs/progress.md current for Hyperion collaborators. Preserve published history; add follow-up context rather than rewriting it.


Laptop resource policy (user request, 2026-11-01): this workstation has about
12GiB RAM and no swap. Keep heavy compilation, source extraction, image assembly,
compression and QEMU on the R730/build server, never start local fallback builds
without a new user request. Use one heavy remote job at a time by default, with
explicit CPU/memory limits (normally4 CPUs/6GiB; justify larger jobs). Keep local
commands short and output bounded; summarize logs on the server instead of
streaming whole logs or repeated full build trees into the editor. Reuse one
existing viewer and do not automatically reopen batches of terminals/browsers.
Use one-thread limits for local BLAS/OpenMP/FFmpeg work if unavoidable. Check
available laptop memory and own process/thread impact at substantial job starts
and after symptoms; do not kill user apps, change swap, or tune services merely
from a snapshot. Remove only identified obsolete task-owned processes/tunnels.
Prefer a server-hosted noVNC proxy with loopback SSH forwarding.

Debian-first build policy (user clarification, 2026-11-01): read
`docs/debian-port-build-contract.md`. Patched compiler/runtime/board support
forms the foundation; Debian source dependency/profile semantics determine
build readiness and binary Depends/Pre-Depends determine installation order.
The recipe allowlist is not a dependency solver. Progress toward clean,
package-managed apt/sbuild build roots and repository-driven dependency
resolution; do not perpetually extend ad hoc sysroot/shlibs patches across
ordinary packages. Preserve normal Debian feature/setup behavior and close
bootstrap cycles with appropriate profiles and subsequent required full builds.
Our tooling must use real packages and dependencies in that same process.

Target architecture scope (user correction, 2026-11-01): source/package builds
are powerpcspe only. Use existing Debian host binaries for scripting and build
orchestration; do not expand target dependency work into rebuilding amd64 libc
or other native counterparts. Keep host compiler tooling outside the target
archive. Cross-compilation has a host and a target, but this is not a multi-target
archive rebuild. Resolve target dependencies in the target environment.


Standard-builder correction (user direction, 2026-11-02): use Debian-created
build roots (mmdebstrap buildd) and sbuild's normal dependency resolver for
ongoing package closure. Archive/pool artifacts accumulate; individual build
roots remain disposable. Keep lab wrappers limited to source/patch/hash intake,
resource bounds and result retention. Do not expand the legacy cumulative-root
queue or diagnostic-name planner into a replacement dependency solver. The
reviewed source Build-Depends/profiles and genuine package repository metadata
are authoritative. Existing direct-build scripts are bootstrap/diagnostic
evidence, not the default build-service architecture. Follow the current
docs/debian-workflow-audit-20261102.md and record actual acceptance before
claiming the52-source gap or a new desktop image is complete.


Historical bootstrap base (2026-11-02; superseded for compiler selection by
the GCC14-only direction above): profiles/trixie-spe-base.lock.json pins
Linux6.12.115-2, glibc2.41-12+deb13u4, GCC8.5.0/SPE SDKtabor5 and the immutable
20261102T220000Z Debian/debian-security snapshot. No automatic base refresh or
live-mirror fallback. A mismatch fails and remains recorded; upgrades require
an explicit reviewed baseline change. Build roots must carry the matching lock
hash. A newer mirror package is not a reason to chase another base version.


R730 concurrency (explicit user direction, 2026-11-02): use up to4 independent
Debian-dependency-ready package jobs concurrently, each bounded to4 compiler
jobs/4 CPUs and6GiB, after checking server headroom. The native metadata planner
is capped at1 CPU/3GiB and the controller at1 CPU/1GiB. This supersedes the
single-heavy-job default for this reviewed R730 package batch only; the laptop
still runs no builds. Debian dose-builddebcheck determines dependency-set
installability; sbuild/apt installs the actual native tools and SPE development
packages before compiling. Recheck after accepted artifacts change. Do not
queue known-blocked consumers merely because their names follow a failed source.

Build-server provisioning (user direction, 2026-11-02; clarified after the
2026-11-04 workflow review): keep the selected scope's native tools and broad
verified download cache on the R730. Each source receives a qualified clean
buildd root; sbuild/apt installs its dependencies and honors Build-Conflicts.
Do not equate broad server provisioning with a universally preinstalled root.
Preserve the frozen baseline and genuine package state. Extend SPE dependency
producer intake from Debian metadata; native tools do not replace SPE libraries.


Harness boundary (user clarification, 2026-11-04): this is a Debian port, not
a replacement cross-build system. Wrappers supply reviewed patched sources,
compiler/architecture registration, standard build requests, resource bounds
and evidence retention. Debian source metadata/profiles, dpkg, apt and sbuild
own dependency and cross-build semantics. Diagnostic inventory, artifact
receipts and native-version comparisons must not become competing dependency
or automatic version-selection authorities. Resolve incorrect inputs or
missing package metadata at their source; do not compensate by layering more
consumer environment overrides, guessed dependency rules or fabricated state.
Any build-order or binary-rebuild request must remain explicit and traceable
to Debian metadata and actual bootstrap/coinstallation evidence.

Desktop browser preference (user,2026-11-05): use Opera for browser views and
links, reusing its existing session. Avoid launching Chrome. This preference
does not authorize changing system defaults or closing the user's browsers.

AMDGPU source/debugging workflow: use `.agents/skills/tabor-amdgpu-investigate`
for GPU initialization/render defects and `.agents/prompts/amdgpu-investigate.md`
for continuation. Keep physical tests distinct from generic kernel build work.

Dependency output rule (user, 2026-11-19): every dependency source build must
produce and retain every applicable Debian binary, including all development
packages and matching Architecture: all data. Request arch-any and arch-all by
default. Preserve package splits and index all outputs together; do not filter
packages to a runtime allowlist. A build missing declared outputs is incomplete,
even if compilation passed. Bootstrap/profile/arch-only passes require explicit
completion tracking and a later full build; never silently call them complete.

Factory focus (user, 2026-11-19): follow the current requested applications/GPU
priority rather than restarting historical base-image gates. Use the maintained
factory plan and registry, grouped shared blockers and existing verified artifacts.
Preflight patched source metadata, actual profiles, complete binary mode, override
dependencies and the real package pool. Qualify demonstrated compiler/runtime
capability gaps before consumers. Keep useful active jobs and immutable submissions;
verify fixes enter the next snapshot. Do not create another dated plan or one-off
build engine for every retry, increase failure limits as a substitute for fixes,
or describe preparation/queued services as compilation or accepted packages.

Progress gate: before submitting another app wave, retain a machine-readable
review of the whole selected batch's detected dependency gaps using patched
DSCs, Build-Depends-Indep and registry overrides. Map each gap to an existing
artifact/index issue, a queued producer, native-tool correction, or explicit
unresolved intake/architecture blocker; include sources absent from the audit.
Track incomplete binary sets separately. Compare with the preceding review:
name newly accepted complete source sets, remaining gaps and regressions.
A queued run alone does not establish progress. Do not repeat successful
compilation after a post-build accounting failure: verify retained hashes and
payloads, preserve the failed receipt and recover accounting when possible.

Target performance: treat the board, not the build server, as the runtime budget.
Consult Forge docs/target-performance.md and profiles/target-performance.json.
Review CPU/ISA/endian assumptions, memory use, CPU-heavy thread pools and latency
for requested workloads; preserve normal features and security hardening. Use
qualified compiler defaults, not blanket -O3/fast-math/LTO/native flags. Require
physical before/after evidence for performance claims. Share applicable fixes
across boards, with separate ISA/ABI profiles and hardware qualification.

PPC reference-first repairs (user, 2026-11-27): for failed application and
library builds, inspect the matching successful PPC32 package and its Debian
source rules, patches and configuration in the R730 X5000/Debian Ports mirror
before inventing a workaround or declaring an architecture limitation. Let the
proven recipe guide the SPE adaptation; compare exact versions and preserve our
qualified ABI and verified graphics fixes. Recover already built dev/data outputs
and indexing errors before recompiling. Mirror binaries are reference evidence,
not assumed SPE-compatible installation candidates. Record concrete differences
and verify the corrected frozen source/build request, not merely queued activity.

# Debian Ports & Cross-Compilation Protocol (MANDATORY)

For Debian package or source work, complete the discovery below **before editing** `debian/*`, upstream source, patches, build profiles or dependency metadata. Run the commands in the exact selected source tree and actual clean sbuild/chroot environment or against its frozen package indexes, not just the R730 host. Record the commands, source/version, profiles, host/target roles and results. If an environment lacks a required facility, report it accurately and inspect the corresponding qualified build root; do not silently assume it is missing from the factory.

## 1. Discover before changes

Set `TARGET_ARCH` to the requested Debian target (for the A1222, `powerpcspe`); verify it in the selected port and the qualified GCC14 SDK. Do not guess compiler prefixes, multiarch paths, dependency names or architecture compatibility.

```sh
dpkg --print-architecture
dpkg --print-foreign-architectures
apt-cache policy
dpkg-architecture -a"$TARGET_ARCH"
dpkg-architecture -a"$TARGET_ARCH" -qDEB_HOST_GNU_TYPE
dpkg-architecture -a"$TARGET_ARCH" -qDEB_HOST_MULTIARCH
apt-cache policy "crossbuild-essential-$TARGET_ARCH"
apt-get build-dep -s -a "$TARGET_ARCH" .
```

Inspect `debian/control`, the matching `.dsc` `Build-Depends*`/`Package-List`, `debian/rules`, source patches and exact feature flags. Also run `dpkg-checkbuilddeps -a"$TARGET_ARCH" -Pcross,nocheck` in the source tree, noting it checks the **current dpkg database**, not an unmounted cross chroot. Use `-B` for an intentional architecture-only check and document the separate Architecture:all outputs. Check `dpkg-query -W`, `apt-cache policy <package>`, `apt-cache show <package>` and `apt-cache show "<package>:$TARGET_ARCH"` as applicable; inspect `Provides`, versions and Multi-Arch metadata. Consult the qualified local archive, retained receipts and frozen Trixie/debian-ports indexes before claiming a dependency is unbuilt. `apt-cache policy` shows configured sources and priorities; separately verify authenticated `InRelease`/keyring evidence, architecture coverage and the factory's frozen lock.

For application/library failures, compare the matching Uncle Bob Debian 8 source package, installed package records and config/rules, plus the X5000/ports mirror and already-banked fixes. Treat these as evidence and adapt to the qualified target ABI; do not assume an older binary is compatible. Identify the exact requested feature and explain each additional dependency and its host/target role. Run cheap targeted preflights first. Never start producer chains solely on a first unexplained solver result.

## 2. Cross toolchain and dependency resolution

Use Debian's qualified `crossbuild-essential-$TARGET_ARCH` and package-managed clean build roots. The normal commands, **only in the reviewed intended build root after checking simulation and factory/lock policies**, are:

```sh
apt-get install -y "crossbuild-essential-$TARGET_ARCH"
apt-get build-dep -a "$TARGET_ARCH" -y .
# A specific declared or verified target library, when warranted:
apt-get install -y "<package>:$TARGET_ARCH"
apt-file search -a "$TARGET_ARCH" '<missing-file>'
```

`apt-file` requires an available, up-to-date index. `mk-build-deps -a "$TARGET_ARCH" -i -r -t 'apt-get --no-install-recommends -y'` is an alternative **inside the approved build root**, not on the laptop or production board. Do not install blindly, mutate the host's architecture/repositories, or bypass frozen metadata. The R730 can lack foreign-architecture registration outside sbuild; do not add it to the host as a reflex.

Tools that **execute on the build machine** need a valid build-architecture resolution; use `:native` when needed and supported. Target-linked libraries need target-architecture resolution. Check `Multi-Arch: foreign`, `same`, `allowed`, qualifiers and Debian's actual solver before editing: unqualified does not always mean target, and adding `:native` indiscriminately can break valid dependencies. Separate generated host tools from target libraries and verify coinstallation versions.

## 3. Inspect and scope before building

Use `dh_auto_configure --no-act` from the correct prepared source/build context and inspect `debian/rules` plus its conditional profiles to identify the actual commands and selected features. `dpkg-buildpackage -T <target>` **executes** a rules target; this server's `dpkg-buildpackage` does not support `--dry-run`. Do not present an unsupported `--dry-run` command as an inspection. Confirm exact native tools, target `.pc` files, sysroot, source/patch hashes, profiles, package outputs and the resolved configuration before launching compilation.

The standard reviewed cross-build form is:

```sh
DEB_BUILD_OPTIONS=nocheck dpkg-buildpackage -a"$TARGET_ARCH" -Pcross,nocheck -us -uc -b
```

Apply `cross,nocheck` to cross builds unless the user explicitly directs a different qualified test; `DEB_BUILD_OPTIONS=nocheck` also suppresses tests that honor it. Profiles affect only dependencies annotated for them, and test execution under QEMU is a separate explicit acceptance step. Scope the source, features, binary outputs, job resources and target to the request; avoid automatic feature discovery that pulls unrelated dependency chains. Full package completeness requires every applicable architecture-dependent and architecture-independent output; label split/profile builds and any omitted features as debt until reconciled.

## Hard prohibitions

1. Never run `./configure`, `cmake`, `meson` or `make` outside `dpkg-buildpackage` / `debian/rules`. The user additionally prohibits running autoconf and prohibits unscoped `make all`; no blanket feature probes or unattended producer intake.
2. Never manually set `CC`, `CXX`, `LD` or `PKG_CONFIG_PATH` except for a documented broken upstream build system in `override_dh_auto_configure`, deriving target values from `dpkg-architecture` (including `DEB_HOST_GNU_TYPE` / `DEB_HOST_MULTIARCH`) and validating host/target roles.
3. Never directly modify upstream source without recording the change as a Debian quilt patch (`quilt new`, `quilt add`, `quilt refresh`, `debian/patches/series`). Preserve immutable source inputs and patch hashes, and reconcile any factory-specific patch mechanism with this rule.

User priorities and explicit session instructions take precedence. Confirm actual configure output, build results, package completeness, QEMU execution and physical A1222/GPU acceptance separately; do not claim that a queued job, source preparation or QEMU run proves runtime performance.
