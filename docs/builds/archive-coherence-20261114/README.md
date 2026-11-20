# Archive coherence and acceptance correction — 2026-11-14

The current dependency pool is not a final distribution selection. Inspection
of port-base-runtime-20261114-001-desktop-services-dependencies-1 found 920
artifact records and 111 package/architecture identities with multiple versions.
Receipt classifications: 717 GCC14 non-bootstrap records, 43 GCC14 records
requiring full rebuild, 156 records without compiler evidence, and four explicit
build-root runtime-provider records. Missing evidence does not establish GCC8;
it prevents admission as a qualified final output.

The dependency auditor selects by filename, allowing different binary versions,
and pins libc to one explicit bootstrap receipt (debian-glibc-402). It does not
establish one final distribution package set. Worker reuse exists; per-round
folders alone do not prove duplicate compilation. Reuse checks do not compare
every recipe input, and dependency providers may retain older same-version
patches explicitly. These are limitations to address, not runtime validation.

Local archive admission changes now reject unqualified compiler provenance,
bootstrap/build-root packages, unfinished full rebuilds and conflicting binary
versions or bytes for a package/architecture. Identical copies are allowed.
The archive records binary-selection.json and its digest. Five regression tests
pass; these changes have not been submitted to the server or used to assemble
a distribution. Historical evidence and caches have not been deleted.

The last base runtime round completed with fallout. Linux ATM built successfully.
Glibc failed in dpkg-checkbuilddeps on tabor-spe-toolchain:native >=14.2.0+spe5,
although sbuild's package-version listing contains tabor-spe-toolchain 14.2.0+spe5
and its resolver selected that amd64 dependency. The mismatch between resolver
and final dependency check is unresolved. It is not a verified compiler fix.
The new libc-devtools selection profile passed source preparation, not a normal
libc build. Full base/netinstall acceptance remains outstanding.
