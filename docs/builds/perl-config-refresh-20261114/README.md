# Refreshing Perl's SPE cross configuration — 2026-11-14

The frozen Perl source is 5.40.1-6+deb13u1. Its shipped powerpcspe cross
configuration was generated for 5.28.1, and Debian's version guard correctly
refuses it. There are not two competing Perl source packages.

`probe.py` invokes that exact source's `debian/config.debian` native probing
branch for static/shared/debug configurations, with the qualified GCC14 SPE5
compiler and the corrected qemu-ppc emulator. The equal build/host tuples select
this configuration-probing branch only; the harness runs on amd64 and is not
represented as a native Debian package build.

Target executables run through a private user/mount namespace and its own
binfmt_misc mount. Host emulator registrations and the noVNC guest are unchanged.
The probe uses a private copy of the SDK sysroot, augmented by hash-verified
GCC14 libcrypt, Berkeley DB and GDBM .deb payloads. Those files support runtime
measurements only; they are not a package-installed distribution root or SDK
mutation. Exact library inputs are retained in the server work directory.
The loader and Configure receive explicit paths into this private library root.

The resulting three configurations passed these checks:

- GCC 14.2.0; SPE and no-FPR compiler macros; no x86 compiler macros.
- 4-byte pointers/int/long; 8-byte Perl IV and NV; 16-byte C long double.
- Big-endian byte order (87654321 with Perl's selected 64-bit integer type).
- Berkeley DB and GDBM enabled, preserving Debian's configuration checks.
- Separate compiled/runtime layout probe confirms 64-bit time_t under
  `_FILE_OFFSET_BITS=64` and `_TIME_BITS=64`, plus the expected sizes/endian.

`make-patch.py` checks original configuration hashes and generates the static
config plus zero-context shared/debug diffs in Debian's existing format. Both
flavour patches were applied to the static config and verified byte-for-byte
against the measured result. Probe sysroot/source/SDK paths and build identity
strings are normalized to target/Debian paths; feature answers are not replaced
with PowerPC guesses or copied from the old config. Perl's GPL/Artistic and
component notices remain with its source.

The registered `profiles/sbuild/perl.json` uses the generated packaging patch.
The focused `port-perl-base-20261114-002` queue follows the codec round and
requests a normal Perl sbuild before dependent linux-atm/iproute2 work.
Configuration generation and patch round-tripping are passed; package-build
and installed-base acceptance remain separate gates.

The probe receipt, patch receipt and ABI layout result are retained here.
Full source/probe logs and library input receipts remain under
`work/perl-native-config-probe-20261114-001` on the build server. Early harness
attempts remain as failed logs/directories; missing configuration output is
explicitly rejected even if `config.debian` itself returns zero after errors.

Source preparation passed with the corrected multipart-orig handling in
run-sbuild-package.py. Both `.orig.tar` and named `.orig-<component>.tar`
archives are retained in each source-repack branch. Re-extracting the rebuilt
DSC succeeded and all three SPE cross-configuration files matched exactly.
This is the regression check for the omitted regen-configure component.
The first waiting Perl submission was stopped before compiling and superseded
by round002 with the corrected wrapper. Actual package build remains pending.

Normal sbuild subsequently passed in port-perl-base-20261114-002, producing
five architecture-specific Debian packages. The remaining two deferred sources
are linux-atm (target/native Perl dependency conflict) and its iproute2 consumer
(libatm development library prerequisite). Installed-base acceptance is pending.
