## 2026-11-15 — GObject bootstrap accepted; next dependency round running

Round004 successfully built GObject introspection nogir bootstrap. Round003
also built ALSA, nftables, cracklib2, libpwquality and sndio. No target runtime
or image acceptance implied. Subunit004 installed setuptools but dpkg rejected
python3-setuptools:native: frozen package is Architecture:all/Multi-Arch:foreign.
Retained its original unqualified dependency; python3-all:native remains for
the native interpreter. Actual R730 dpkg-checkbuilddeps -a powerpcspe reproduces
failure for :native and passes unqualified setuptools. Revised patch applies
cleanly; actual retry result pending.

Submitted port-gir-progress-20261115-005 from copied corrected remote project
under submissions/gir-progress-20261115-005/project. Controller is running,
foundation preflight passed; up to4 ready workers at4CPU/6GiB, controller1CPU/1GiB.
Server had124414MiB available, load0.40. Full previous fallout assessed:65 unique
sources, dominated by GIR helper/output closure (10 dh-sequence-gir consumers),
Mesa GLX (5), Python/Bluetooth, subunit/check and further missing producers.
The new accepted GObject bootstrap and corrected subunit are changes justifying
this readiness rerun, not evidence those closures are resolved. Check missing
Architecture:all GIR helper outputs if GLib remains blocked. Full GObject still
needs gir1.2-glib-2.0-dev; no forced target execution or dependency bypass.

## 2026-11-15 — Cross-build blocker retries queued

Post-Python round built ALSA and nftables; cracklib2 still running at submission.
GObject introspection nogir bootstrap compiled its Meson sanity program but
failed executing it through the SPE wrapper. Patch limits wrapper removal to
nogir cross-file generation; real Make generation checked with/without nogir.
Subunit apt resolution requested target Python for build scripting. Its Debian
rules use native Python and setuptools; those two Build-Depends are now :native,
with target C/C++ library dependencies retained. Both patches pass git apply
--check against frozen Debian inputs and retain upstream source versions.

Focused run `port-cross-blockers-20261115-004` submitted under
`tabor-port-pipeline-next`, waiting for `port-post-python-20261115-003` to finish.
One worker, existing 4 CPU/6GiB bound; controller 1 CPU/1GiB. Qualified SPE6/root009
preserved in copied remote submission. Source patches and exact submitted spec
copies retained in docs/builds/cross-blockers-20261115. No successful retry or
runtime acceptance claimed yet. Full GObject rebuild remains required.
