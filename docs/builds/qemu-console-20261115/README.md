# QEMU development console restored — 2026-11-15

Remote systemd unit tabor-qemu-console runs the retained development-base002
rescue initramfs with qemu-live007 kernel. Fresh log and input hashes:
/srv/data1/tabor-build/linux-live-001/work/qemu-console-20261115-001/receipt.json.
No old image/log overwritten; no USB touched. QEMU2 CPUs/1536MiB guest, CPUQuota200%,
MemoryMax3G. Isolated guest has no network. Loopback serial TCP4532 is reached
through the existing SSH gateway; no externally exposed listener.

Verified guest marker TABOR_CONSOLE_OK, uname ppc, mounted /proc and /dev/null.
Visible Terminology window title: Tabor QEMU — development rescue console.
Launcher: /home/auzieman/.local/bin/tabor-qemu-console. Remote raw TTY relay
preserves guest control keys; closing client leaves QEMU running.

This is a stale diagnostic rescue image, not an accepted netinstall. Its saved
libc predates the SPE6 return-address repair. Earlier runtime probes crash Perl
FileHandle/Debconf. Do not run image qualification against that old runtime.
Read-only saved-root inspection: development-base002 has50 installed,4 half-
configured and2 not-installed records. Base003 has56 installed records, but no
installed systemd/apt/openssh-server in its database. Both assembly receipts
failed exit25. The active rescue initramfs is a separate preserved artifact;
root-directory counts are not proof of its exact in-memory package state.

Next image revision: fresh assembly from current qualified runtime receipts and
signed archive, normal maintainer scripts/triggers, empty dpkg audit/apt check,
then persistent disk-root login/network/key SSH, package install and reboot.
Package builds continue independently; no base image or hardware acceptance claimed.
