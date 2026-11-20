# Base runtime dependency-check correction

The previous glibc build failed before compilation. Apt/sbuild selected the
installed amd64 tabor-spe-toolchain 14.2.0+spe5, but dpkg-checkbuilddeps rejected
our explicit `:native` dependency. The SDK is `Multi-Arch: foreign`.
Dpkg/Deps/KnownFacts.pm explicitly rejects `:native` for a foreign package;
an unqualified dependency accepts it as intended.

Reproduced inside the retained qualified buildd root:

* dpkg-query: tabor-spe-toolchain 14.2.0+spe5 amd64 foreign install ok installed.
* dpkg-checkbuilddeps -a powerpcspe -d 'tabor-spe-toolchain:native (>= 14.2.0+spe5)' /dev/null: exit 1.
* Same check without `:native`: exit 0.
* Explicit `:amd64` also passes, but the patch remains build-architecture neutral.

Both full and base glibc packaging patches and their registered hashes now use
the unqualified dependency. Compiler package/version and SDK bytes are unchanged.
This is not a dependency-check bypass or a fabricated package record.

Normal retry: port-base-runtime-20261114-002. Source preparation and the
previously failing dpkg-checkbuilddeps gate passed. The actual sbuild log now
contains GCC14 SPE compilation of glibc iconv objects using the qualified SDK.
Completed package acceptance must still be read from the actual build receipt.
The previous Linux ATM correction already produced real successful packages.

Follow-up port-base-runtime-producers-20261114-001 includes the previously
registered but unselected corosync/dlm/sanlock producers for LVM/devmapper,
plus libbpf 1.5.0-3 from authenticated frozen source metadata for iproute2.
No LVM clustering functionality was removed. Intake/cache receipts:
work/base-network-intake-20261114-001 and work/base-network-cache-20261114-001.
These are build requests, not completed producer packages.

## Packaging failure discovered after compilation

Runtime round002 compiled glibc but failed packaging: debhelper excluded libc6
because rebuilding debian/control used libc6_archs in debian/rules.d/control.mk,
which lacked powerpcspe. Both packaging patches now update this authoritative
architecture list, not only the generated control. Source preparation also
regenerates debian/control explicitly. Actual make control generation and
`dh_listpackages -a` with SPE/base profiles selected libc6/libc6-dev/libc6-dbg/
libc6-udeb and omitted only libc-devtools as intended. This diagnostic used the
retained extracted source; original source archives and prepared DSC are intact.

Producer round001 was stopped during metadata audit, before package workers,
and marked superseded to avoid repeating that known stale recipe. Corrected
producer round002 is submitted, using stable current workspace navigation and
once-per-stage reuse indexing. Its actual result remains a separate gate.

## Actual corrected build result

Producer round002 glibc passed sbuild (exit0): six architecture .debs and
libc6-udeb, with qualified GCC14 SPE5 compiler provenance. Bootstrap,
build_root_only and required_full_rebuild are all false. The actual profile
is cross,nocheck,nobiarch,pkg.glibc.nodevtools. Libbpf also passed (two .debs).
The round remains active; this is package acceptance, not target installation.
