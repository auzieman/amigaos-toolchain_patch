# Focused Debian base round

Run `port-netinstall-base-20261113-001` selects47 base/library producer sources,
uses qualified GCC14 SPE5/root008 and reuses matching accepted package outputs.
Normal Debian dose/sbuild dependency handling remains authoritative.

Missing producers were taken from the authenticated frozen Sources indexes and
cached with hash checks:

| Source | Version | Observed prerequisite |
| --- | --- | --- |
| libfido2 | 1.15.0-1 | OpenSSH libfido2-dev |
| linux-atm | 1:2.5.1-7 | iproute2 libatm1-dev |
| cmocka | 1.1.7-3 | tpm2-tss libcmocka-dev, feeding the GnuPG chain |
| valgrind-if-available | 3.18.1-1-1 | D-Bus architecture-aware dependency package |

Debian copyright files were reviewed: libfido2 BSD/ISC/public-domain component
notices; cmocka Apache/BSD/Expat; linux-atm copyright.header GPL2;
valgrind-if-available GPL2+. Preserve upstream and Debian notices in the sources
and packages. No unsupported target Valgrind implementation is added.

Glibc now has a standard full-build specification. Runtime restoration patches
0001–0003 are carried through quilt. A separate packaging patch registers SPE
binary architectures, explicitly selects the qualified native GCC14 SDK and
unversioned SPE compiler entrypoints, and selects cross objcopy/objdump.
Debian-generated control files retain GCC14 dependencies for other architectures.
The profile is cross,nocheck,nobiarch, with no stage1/stage2 feature omissions.
Source preparation passed; this does not establish compilation or installation.

Nano's gnulib strcasecmp macro already computes a documented cross fallback but
passes an empty AC_RUN_IFELSE cross action, which Autoconf treats as fatal.
The correction supplies `:` so that fallback can be used. It does not add a new
guessed cache answer. The normal package retry
`port-nano-cross-retry-20261113-001` was initially queued, then superseded while
still waiting (see its superseded.json) by the combined51-source base follow-up
`port-netinstall-base-20261113-002`. Active base workers were left running.

CMocka and valgrind-if-available passed their complete package builds in round001.
The following additional sources were pinned/cached after Debian's next checks:
libcbor0.10.2-2 (libfido2), Perl5.40.1-6+deb13u1 (normal base and linux-atm), and
libgd2 2.3.3-14~deb13u1 (full glibc profiling tools). Debian copyright records
retain libcbor's Expat license, libgd's component-specific GD/MIT/BSD/GPL and
other notices, and Perl's GPL/Artistic and component-specific notices. Round002
includes them and the nano correction, and waits for round001 to finish.

Promotion order: build pipeline → QEMU installation and boot validation → PNY
staging → physical boot validation. Package, emulator and hardware acceptance
remain separately recorded. Full Debian Installer udebs/platform integration
remain part of the netinstall deliverable after the installed-base closure.
