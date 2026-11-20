# sbuild installed-input hook correction — 2026-11-15

The completed `port-gated-dependency-round-20261115-001` batch has one
attempted build failure: Python 3.13 stopped in `run-starting-build-commands`.
Its remaining fallout contains 70 distinct dependency-blocked sources (including
the separate full Python request). These are not 70 compilation failures.

Installed sbuild's `Sbuild::Build` expands percent escapes before invoking the
shell. The hook's `printf '%s\\n'` therefore became a printf format containing
sbuild's interactive-shell command. `sha256sum -c` received no checksum lines.
No compiler invocation was reached, and this was not a header hash mismatch.

`scripts/build_input_gate.py` now escapes literal percent characters for that
outer layer, including percent characters in evidence paths. Package versions
and SHA-256 checks remain mandatory. Package receipts now retain the input-gate
module hash alongside the build recipe hash.

Four regression tests passed on the Debian build server: matching installed
inputs pass; incorrect versions and incorrect hashes fail without the success
marker; percent characters in paths are escaped. Local execution requires
Debian dpkg and is skipped where it is unavailable. Five existing retry-policy
tests also pass.

The focused retry is `port-python-hook-20261115-002`, using an isolated copy of
the previous remote submission with only the correction and a Python-only plan.
This preserves its qualified GCC14 SPE6 SDK and buildd root009; local older
SPE5 defaults were not substituted. The controller is bounded to 1 CPU/1 GiB;
one normal sbuild worker is bounded to 4 CPUs/6 GiB. Prior logs, source caches,
SDKs, roots and artifacts are retained. The submission's `correction.json`
records before/after hashes.

The real sbuild retry passed both installed SDT header hashes, emitted
`TABOR_BUILD_INPUTS_VERIFIED`, and proceeded through configuration into GCC14
compilation. This qualifies the corrected hook in the actual build namespace.
Package completion remains pending; do not widen the selected dependency
closure until the representative build is qualified. Target installation,
QEMU boot and physical acceptance remain separate gates.

## 2026-11-15 — Python bootstrap passed; dependency batch resumed

`port-python-hook-20261115-002-base-libraries-python3.13` completed normal
sbuild successfully at 16:38:39Z (14m14s), version 3.13.5-2+deb13u5.
Both installed SDT header hashes passed. Bootstrap packages are built, not
installed/tested on target. Full Python remains deferred on
libbluetooth-dev:powerpcspe. Previous broad fallout was one hook failure and
70 unique dependency-blocked sources; no new compilation failure in this retry.

Resumed `port-post-python-20261115-003` on R730 using a copy of the corrected
remote submission, retaining qualified SPE6/root009 and existing source scope.
Controller tabor-port-pipeline is bounded to 1 CPU/1GiB; up to four ready workers
retain existing 4 CPU/6GiB limits. Server had 124543MiB available and load 0.31.
Reuse inspected qualified outputs and let Debian readiness select work; no
unchanged failed source is deliberately forced. Image/netinstall and target
runtime acceptance remain pending. Remote project:
`/srv/data1/tabor-build/linux-live-001/submissions/post-python-20261115-003/project`.

