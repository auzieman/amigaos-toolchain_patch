# Base build dependency review

Debian dose checked 165 individual Build-Depends/Build-Depends-Arch relations
for libftdi1, policykit-1, tpm2-tss, systemd and the full gnupg2 source under
cross,nocheck,noinsttest. Sixteen relations were unsatisfied in the current
package pool. These are not16 failed compiles, not16 binary output packages,
and not proof that every recursively required producer is now accounted for.
Whole-source coinstallation still uses the normal Debian audit and sbuild.

The same review exposed Debian's implemented pkg.gnupg2.gpgvonly profile,
which retains gpgv without the unrelated full GnuPG/TPM build chain. Init010
selects that normal base package profile. The full GnuPG suite remains later
work, and TPM2 is still required by the selected full systemd recipe.
Do not treat a source download or submitted profile as a passing package build.
