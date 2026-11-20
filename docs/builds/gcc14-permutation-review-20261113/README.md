# Shared GCC14 failure review — 2026-11-13

Berkeley DB 5.3 and systemd fail in the SPE backend's permutation emission:
GCC14 passes memory-backed V2SI operands, but the restored SPE merge machine
patterns require GPR operands. The common rs6000_expand_vec_perm_const_1 helper
constructed vec_concat/vec_select directly without forcing those loads into
registers. A two-line __builtin_shufflevector test reproduces the same vregs /
extract_insn ICE with the accepted compiler.

Candidate patch0019 forces both inputs into registers at that common emission
boundary. An isolated compiler rebuild succeeds. The accepted compiler fails
[the retained fixture](permutation-runtime.c); the candidate compiles it and
runs all 64 memory/register/permutation cases on e500v2 QEMU, exit0. See
[results](permutation-qualification.json). This is focused compiler acceptance,
not proof that either complete package rebuild succeeds. SDK/root/package
promotion remains pending; existing batch/compiler artifacts are unchanged.

The first isolated rebuild omitted its read-only build-sysroot mount; that
infrastructure failure and successful retry are retained on R730 in
work/gcc14-perm-fix-20261113-001. No source/compiler flag workaround was applied
to Berkeley DB or systemd; vectorization remains enabled.

## Downstream dependency review

- systemd/udev/login and Berkeley DB are required final-foundation outputs even
  when historical packages permit downstream bootstrap builds.
- HarfBuzz requests dh-sequence-gir:powerpcspe. The frozen native metadata shows
  this is provided by gobject-introspection (Multi-Arch:same), not an arbitrary
  architecture-independent executable to replace blindly with :native.
  Its source1.84.0-1 is pinned in the inventory but omitted from the live plan.
- python3.13 needs target libbluetooth-dev. BlueZ is selected in the full plan
  but not its bootstrap producer phase. Python development libraries then gate
  ALSA, and libasound2-dev gates libsndfile.

The next plan includes pinned gobject-introspection and BlueZ in producer
selection; Debian dose/apt still chooses readiness and dependencies. The running
submission keeps its immutable inputs. Do not strip GIR/Python features merely
to turn these holds green. Re-audit and retry changed inputs after SDK promotion.

Fresh probes compiled with the candidate cc1/cc1plus also pass all nine C ABI
and four C++ checks, retaining the existing GCC14 runtime libraries and private
corrected QEMU. [ABI results](abi-regression.json),
[C output](spe-abi-regression-runtime.log),
[C++ output](spe-cxx-regression-runtime.log). This does not promote a new SDK
or assert that complete Berkeley DB/systemd package retries have passed.

## Queued acceptance retries

SDK `14.2.0+spe4` and matching cross-build essential `1.0+spe11` are packaged.
The clean root installs them through apt/dpkg. Its installed compiler compiles
and runs the 64-case fixture: [installed qualification](installed-qualification.json),
[SDK receipt](sdk-package.json), [root receipt](shared-root.json),
[cross-core receipt](cross-core.json).

`port-gcc14-failure-retry-20261113-001` is queued after the existing broad run003,
unit `tabor-port-pipeline-next`, with only Berkeley DB and systemd selected.
The predecessor may have the known failures; it must still finish normally.
The reviewed qualification-only plan is limited by compiler-policy's explicit
two-source allowlist; broad submission remains blocked until complete consumer
qualification passes. The negative broad-submission check and compiler-provenance
unit test pass. Existing source builds continue with their pinned SDK3 inputs.
No complete package retry or new image acceptance is asserted yet.
