# Debian identities for existing SPE build-host tools

These dependency-only packages depend on the exact qualified SDK, which owns
all compiler/binutils command paths. They do not fake missing functionality.
Architecture:all describes the packages' documentation-only payload; explicit
amd64 dependencies constrain installation to the actual build-host foundation.
Binutils uses Multi-Arch:allowed for consumers with :any, GCC uses foreign for
cross-build consumers. Nothing is installed onto the A1222 by this work.

Built with dpkg-buildpackage --build=source,all on the R730. Verified real SDK
compiler version/triplet, all nine binutils aliases and an ELF32 big-endian SPE
object. Artifact hashes and tool evidence:
work/spe-debian-tool-identities-20261116-002/receipt.json and tool-validation.json.
The dependency audit now accepts full GLib; a clean sbuild install remains the
integration gate. These packages do not provide Rust, Fortran or target GCC.
