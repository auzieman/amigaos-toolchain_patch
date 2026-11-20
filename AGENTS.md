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
