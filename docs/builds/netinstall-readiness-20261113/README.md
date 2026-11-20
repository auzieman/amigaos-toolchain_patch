# Installed-base readiness check

The current selected GCC14 build receipts contain apt, bash, coreutils, dpkg,
base-files, base-passwd, dash, ifupdown, dhcpcd-base and less. Systemd-sysv and
udev exist from the recorded stage1 build; the required full rebuild remains.
See selected-base-inventory.json for exact receipts and package hashes.

This is an inventory of selected build outputs, not an apt dependency solve.
Absence here does not itself mean a missing provider: the foundation has
separately named runtime providers, and architecture-all packages can come from
the authenticated frozen Debian archive. Do not infer missing runtime packages
from filename aliases or use this inventory as a second dependency solver.

Concrete current base closure work:

* glibc: the standard patched-source package specification is still missing.
  Raw compiler/runtime validation does not produce a configured libc-bin package.
* openssh: latest Debian readiness report requires target libfido2-dev.
* iproute2: latest report requires target libatm1-dev.
* gnupg2/gpgv producer: latest report requires target libtss2-dev.
* full systemd: libcryptsetup-dev -> cryptsetup -> libdevmapper-dev -> LVM
  development producers remain in the actual Debian build dependency chain.
* nano: a separate strcasecmp runtime configure check needs a measured cross
  answer. It must not prevent a shell/apt base trial once that closure is ready.

Prioritize this base closure and a signed archive apt installability check,
then normal mmdebstrap configuration and QEMU boot. Do not wait for the complete
desktop/application build-dependency closure. No image assembly or USB write
was performed by this inventory check.
