---
name: tabor-debian-port
description: Prepare, build and diagnose Debian Trixie powerpcspe sources with the maintained APT/dose/sbuild factory, complete binary outputs and qualified GCC14 inputs. Use for shared dependency, cross-build metadata, packaging and build-queue failures.
---
Read AGENTS.md, profiles/compiler-policy.json and the relevant current build
checkpoint. Consult docs/debian-port-build-contract.md and
docs/port-build-pipeline.md when changing the workflow. Read only the task/progress
sections needed for the user's current objective. Live receipts and processes
establish state; old skills, prompts and checkpoint prose cannot reopen completed
gates or redirect the user's requested apps/GPU work to an older milestone.

## Prepare before retrying

- Reconcile the active and queued immutable submissions, accepted artifacts and
  last completed fallout. Group failures by acquisition, root setup, dependency
  installation, capability, source compilation, packaging, indexing or runtime.
  Investigate shared producers once, across the selected closure.
- Check whether each missing runtime/development/data binary was already built,
  whether its exact version/architecture is usable, and why the verified pool or
  APT index did not include it. Reuse matching accepted artifacts and caches.
  A new SDK or run ID is not sufficient reason for a mass rebuild.
- Maintain one current selected-source plan and override registry. Use frozen
  authenticated Debian binary/source metadata and real receipts to expand
  producer intake. Prepare the whole selected closure, not a succession of
  guessed consumer dependencies. Keep dated snapshots as history and use the
  existing engine instead of adding another queue/probe implementation.
- Audit the actual patched DSC with its profiles, full arch-any/arch-all mode,
  extra build dependencies, Build-Conflicts and qualified native/target pool.
  Include Build-Depends-Indep whenever the worker builds independent outputs.
  Preserve the resolved request and APT selections in JSON. A source-name probe
  against unpatched archive metadata does not validate a patched request.
- Identify each tool's role from its actual invocation. Executable generators,
  rustfmt and esbuild run on the build host; target headers, runtimes and link
  libraries remain target packages. Respect Multi-Arch and Architecture: all
  semantics. Do not blanket-add :native, remove target -dev dependencies, rewrite
  installed metadata or substitute an ABI to satisfy the solver.
- APT cannot verify that a compiler support archive contains usable test/panic
  runtimes or that a generator executes correctly. When a failure demonstrates
  such a gap, qualify small representative compile/link/tool probes with the
  exact installed inputs before the expensive build. Fix the shared producer;
  preserve the old qualified package and version the repaired candidate.

## Execute and close the loop

Use scripts/submit-port-build.py and the existing bounded server workers within
AGENTS.md limits. Keep independent ready jobs moving. Refresh dependency readiness
when accepted producer outputs change. After a zero-output round, fix the shared
cause before resubmitting an equivalent wave. Retrying unchanged fingerprints or
raising a failure limit is not a remediation. Record a reviewed release of a
hold after an actual correction. Do not copy edits into a running snapshot;
verify them in the next submission and supersede only confirmed waiting work.

Every source build must retain every applicable Debian output: runtime, all
-dev packages, tools and matching Architecture: all data. Request arch-any and
arch-all by default; inspect Package-List against actual binaries. A successful
compiler exit with missing declared packages is an incomplete source build.
Bootstrap/profile/binary-NMU passes retain explicit omitted-output/full-rebuild
debt. Close it with the required full or independent pass; do not reduce normal
features simply to make the package count increase. Index eligible outputs
together using the existing archive mechanism and check actual APT installation.

Keep broad native provisioning and download caches separate from disposable
clean buildd roots. Let sbuild/apt install the real request and honor conflicts.
For root/cache/namespace fixes, test the same sbuild user, UID mapping, mounts,
resolver and cache path as the worker. Fix measured foundation failures centrally;
do not invent configure answers or unrelated per-consumer environment workarounds.

## Boundaries and reporting

Forge owns the distribution factory and packaging; this tree remains authoritative
for compiler/runtime/kernel/driver work and still contains running factory parts.
Capture improvements in the maintained implementation and reviewed Forge exports.
Route compiler/backend defects to tabor-spe-forward-port and board/kernel work to
tabor-kernel-build when that work is needed, without reopening qualified gates.

Target: GCC14 powerpcspe / powerpc-linux-gnuspe, P1022 e500v2, ELF32 big endian.
Preserve qualified SPE/long-double flags, compiler policy, source/patch/configuration
and artifact hashes. GCC8 is retained bootstrap history. No AltiVec/classic FPR
substitution or blind userspace-flag reuse in the kernel.

Report actual worker activity, accepted source/binary outputs, archive availability,
grouped blockers and the next concrete action. Source preparation, dependency setup,
compilation, package completion, installation, QEMU and physical validation are
separate results. An active controller or queued package is not a compiling app.
Assemble target roots through apt/dpkg with normal maintainer scripts/services.
Preserve working sessions and prior artifacts. Follow the publication instructions
for reviewed exports; include relevant skills/prompts and exclude credentials,
local account/network setup, bulk logs and SDK binaries. No automatic remote push.

## Evidence required before another app pass

 before submitting another app wave, retain a machine-readable
review of the whole selected batch's detected dependency gaps using patched
DSCs, Build-Depends-Indep and registry overrides. Map each gap to an existing
artifact/index issue, a queued producer, native-tool correction, or explicit
unresolved intake/architecture blocker; include sources absent from the audit.
Track incomplete binary sets separately. Compare with the preceding review:
name newly accepted complete source sets, remaining gaps and regressions.
A queued run alone does not establish progress. Do not repeat successful
compilation after a post-build accounting failure: verify retained hashes and
payloads, preserve the failed receipt and recover accounting when possible.

## Hardware-aware package qualification

Target performance: treat the board, not the build server, as the runtime budget.
Consult Forge docs/target-performance.md and profiles/target-performance.json.
Review CPU/ISA/endian assumptions, memory use, CPU-heavy thread pools and latency
for requested workloads; preserve normal features and security hardening. Use
qualified compiler defaults, not blanket -O3/fast-math/LTO/native flags. Require
physical before/after evidence for performance claims. Share applicable fixes
across boards, with separate ISA/ABI profiles and hardware qualification.

Recurring Python split: cross-build audit must run `cross_build_roles.py` on
active patched dependencies, including independent outputs. A target
`python3-dev` wrapper also pulls a target interpreter; review native
`python3-dev:native` plus target `libpython3-dev` (and versioned equivalents)
before dispatch. Preserve version constraints and bindings. Resolve the
hash-pinned role hold or record a source-specific justified exception; never
silently disable the binding. See Forge `docs/cross-build-roles.md`.
