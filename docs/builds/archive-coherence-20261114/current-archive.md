# Current signed archive

Stable server path: `/srv/data1/tabor-build/linux-live-001/archive/current`.
This is a navigation link to an immutable signed snapshot, separate from the
current build controller and from its disposable sbuild roots. Earlier signed
snapshots remain intact. Do not treat work-directory unions as an archive.

Snapshot `base-20261114-005` contains 813 binary packages, selected from 190
successful source receipts, including the explicitly pinned final GCC14 runtime
packaging receipt, plus 18 authenticated unmodified Debian Architecture:all packages. Selection, bootstrap/compiler checks, conflicting-version
rejection, package hashes and signature verification passed. The archive's
binary-selection.json pins one version and payload per package/architecture.
This is archive acceptance, not proof of a complete installable base.

Repeatable selection uses scripts/prepare-distribution-manifest.py with the
frozen project, base and a new output, plus
`--additional-receipt work/gcc14-final-runtime-20261114-002/receipt.json`.
The resulting manifest is passed to scripts/build-private-apt-archive.py.
That script signs using the private server signing directory outside exports.
Only after successful signature/receipt checks is archive/current advanced.

The source inventory selects recorded whole-source builds matching the current
source version, binary rebuild request, build profiles, patch hash, payload
inspection and accepted compiler policy. The manifest retains the actual chosen
receipts/hashes and exclusions. apt still owns dependency resolution and normal
installation. The standard GCC14 runtime packages provide versioned aliases for the earlier
build-root package names; the payloads are the same qualified runtime libraries.
No dummy dependency packages enter the archive.
