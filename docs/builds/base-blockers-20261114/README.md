# Base prerequisite follow-through — 2026-11-14

The normal GCC14 sbuild round `port-base-blockers-20261114-001` built wtmpdb
0.73.0-3+deb13u1 successfully: wtmpdb, libwtmpdb0, libwtmpdb-dev and libpam-wtmpdb.
The controller refreshed dependency readiness and then built OpenSSH
1:10.0p1-7+deb13u4 successfully using the supported pkg.openssh.nognome profile.
PAM/OpenSSL/client/server functionality remains selected. Graphical GNOME
askpass is the deliberately omitted package, to be revisited for the desktop.
These are package-build results, not installed-base SSH/PAM acceptance.

Frozen source intake:

- base-producer-sources-20261114.lock.json: libavif 1.2.1-1.2 and
  wtmpdb 0.73.0-3+deb13u1, each verified against authenticated frozen Sources.
- base-codec-sources-20261114.lock.json: the missing direct libavif dependencies
  aom, cjson, dav1d, gdk-pixbuf, libwebp, libyuv and svt-av1. These are explicit
  Build-Depends (and some development-package Depends), not guessed runtime
  requirements of the console base. Debian determines build readiness.

Copyright files were read and retained beside the server intake receipts.
libavif carries BSD/MIT/Apache/CC0 and an IJG-style attribution license;
wtmpdb carries BSD-2-Clause/GPL-2+ notices. Codec source notices include
BSD/ISC/MIT/Apache/public-domain, SVT's BSD-3-Clause-Clear and component LGPL,
and gdk-pixbuf's LGPL/GPL/CC0 records. Preserve those component-specific notices;
this intake does not replace their licensing with a project-wide license.

libavif uses its supported nodoc profile; codec capabilities remain selected
according to Debian's architecture conditions. Full glibc still depends on the
ordinary libgd-dev producer chain. No custom no-libgd libc profile or feature
stripping was added to bypass it.

Perl's unchanged stale cross-configuration failure recurred in the base round.
The dedicated isolated runtime/configuration probe is separate work; no Perl
package is accepted until the refreshed configuration passes a normal build.
Do not queue another unchanged Perl request merely because the package pool grew.

All compilation uses the qualified GCC14 SPE5 SDK and clean root008. Historical
GCC8 packages remain excluded from final target acceptance. The interactive
noVNC diagnostic guest on desktop3 remains independent of these builds.

The following direct producer builds also completed successfully in
`port-base-codecs-20261114-001`: cjson, dav1d and libyuv. The codec round remains
running; the refreshed Perl round002 waits for it. These three successes are
additional source builds, not evidence that the remaining codec/GD/glibc closure
or an installed Debian base has completed.
