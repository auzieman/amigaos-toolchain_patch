# GCC14 shell boot and Debian base assembly — 2026-11-14

A real QEMU system boot of the current GCC14 Debian `bash-static` package passed.
The guest reported Bash 5.2.37 and executed builtins and integer arithmetic.
See `boot-result.json` and `serial.log`. The retained kernel is a known earlier
QEMU fixture; this test qualifies shell execution, not a newly installed Debian
root, PAM, networking, apt, shutdown, or the full SPE floating-point ABI.

On the R730, `probe.py` also indexed and signed 687 genuine successful GCC14
Debian binary outputs, excluding build-root-only providers and receipts marked
as requiring a full rebuild. The archive lives under
`work/base-boot-probe-20261114-001/repo`; original artifact hashes and receipts
are retained in that work directory's manifest. This is a candidate assembly
archive, not a release. Architecture-independent base inputs still need their
normal frozen archive intake where absent; no GCC8 target fallback was used.

The actual mmdebstrap minbase attempt first exposed missing native provisioning:
`arch-test` and `qemu-user-binfmt`. Both were installed normally on the builder.
The installed mmdebstrap also omitted the powerpcspe-to-ppc QEMU mapping.
`mmdebstrap-spe.patch` records the one-line correction applied to a separate
copy in the work directory; `/usr/bin/mmdebstrap` was not modified.
With `QEMU_CPU=e500v2`, the real `arch-test powerpcspe` check passed. No emulation
or package dependency checks were suppressed.

The third assembly attempt reached apt and failed resolving Essential packages:
`libc6 (>= 2.41)` and `libsystemd0 (>= 254)` have no installable candidates in
this archive. See `assembly-003.log`. No configured base root exists yet, so
there was no installed-base boot to run. This is an observed assembly failure,
not an inference from source build dependencies or a package count.

Remaining build work:

- Full glibc is prepared, but its normal `libgd-dev` build dependency remains
  unavailable; the libgd2 producer currently needs `libavif-dev`.
- Full systemd still needs `libcryptsetup-dev`; retain the ordinary Debian
  bootstrap/full rebuild distinction.
- Perl 5.40.1's shipped SPE cross configuration is generated for 5.28.1.
  This is one source and stale target configuration, not two source versions.
  Regenerate or review the actual SPE values; changing only the version string
  would not validate that configuration.
- OpenSSH was retried using the source-supported `pkg.openssh.nognome` profile.
  Its rules/control explicitly omit only `ssh-askpass-gnome` and GTK. Normal
  client/server, OpenSSL and PAM remain selected. The dependency audit now
  reports `libwtmpdb-dev:powerpcspe` missing instead of GTK. No SSH compilation
  happened in this retry; the actual producer must be supplied next.

The assembly attempt used system qemu-user with the e500v2 CPU selected.
The separately qualified corrected user emulator remains required for the
known SPE rounding regression; this attempt did not reach target configuration
or floating-point qualification. Neither this boot nor archive assembly is a
physical A1222 acceptance result.
