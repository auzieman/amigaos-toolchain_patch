# Linux ATM native Perl build dependency — 2026-11-14

The accepted GCC14 Perl 5.40.1 build did not resolve linux-atm's cross dependency:
its plain `Build-Depends: perl` asks the cross resolver for target Perl, while
Autoconf requires native Perl. Those two non-coinstallable packages caused the
recorded dose conflict. iproute2 then waited for libatm1-dev.

The exact frozen linux-atm 1:2.5.1-7 rules invoke native autoreconf and
`/usr/bin/pod2man` to generate a manpage during installation. This build role
requires `perl:native`. The one-line Debian control patch changes only that
qualification; ATM libraries/tools and target functionality are retained.

The patch is registered in profiles/sbuild/linux-atm.json and the normal queue
is profiles/sbuild/network-base-20261114.json, run port-network-base-20261114-001.
Debian source preparation and its ordinary dose/sbuild resolver verify the
change. This is a focused two-source request; existing GCC14 Perl and OpenSSH
artifacts are reused, with no unchanged broad codec round resubmitted.

The separate seven-source codec/GD/libc fallout is not cleared by this fix.
Build acceptance and installed base/netinstall readiness remain distinct.
