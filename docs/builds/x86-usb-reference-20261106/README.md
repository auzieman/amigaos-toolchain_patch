# x86 control USB preparation

User-mounted SanDisk Cruzer Glide 14.9GiB, root UUID
f5dc3323-93d0-49bc-a3ea-ffeddb62bbd9, /dev/sdc at preparation.
Existing Debian13.6 amd64 kernel6.12.94 preserved, existing root filesystem retained.
Repaired interrupted dpkg configuration. Installed Debian firmware-amd-graphics
20250410-2, GRUB BIOS tooling, X/amdgpu/libinput, Mesa utilities, xterm and Openbox.
Existing openssh-server retained. Normal package maintainer scripts completed.
No partitioning or formatting; BIOS first1MiB backup retained in ignored work.

Legacy i386-pc GRUB installed successfully, update-grub and grub-script-check pass.
No EFI System Partition exists; UEFI-only boot is not prepared. No tower boot yet.
AMDGPU explicitly added to initramfs-tools/modules; regenerated initramfs verified
contains amdgpu.ko.xz and polaris11_k_smc.bin. Firmware SHA256 matches A1222:
0224af84c74efe8a437ccac8c45f534bca8127ff532cef711ce7157c2ac9bd52.
Offline dpkg audit empty and sshd -t passed. SSH/networkd/capture service enabled.
Ethernet DHCP matches en*/eth*, original interface configuration backed up on USB.
Only existing lab public key appended to root authorized_keys; private key not copied.

Automatic capture service stores /var/log/a1222-x86-reference/<UTC timestamp>/
with dmesg, kernel journal, PCI, module, firmware hashes, DRM connectors and packages.
Manual refresh: capture-amdgpu-reference as root. Graphical test from physical root
console: /root/start-gpu-test.sh, then xterm/glxinfo -B/glxgears.
This is stock Debian x86 control, not identical6.12.113 readback instrumentation.
All three temporary chroot mounts and USB root unmounted cleanly after sync.

## UEFI follow-up

Direct laptop port restores SanDisk identity20054857310C8D61019E and full14.9GiB
capacity after earlier Firebird64MiB enumeration. No assertion of permanent hardware
failure. Confirmed original root UUID. Offline filesystem check passes; standard
resize2fs reduces root to14GiB, subsequent check passes. GPT root GUID/start retained;
BIOS1MiB partition retained; new512MiB FAT32 ESP UUID5D44-2C89. GPT and first/last
MiB backups retained in ignored work before changes.
Debian grub-efi-amd64-bin/signed and shim-signed installed normally. grub-install
x86_64-efi --removable --no-nvram --uefi-secure-boot succeeds. EFI/BOOT/BOOTX64.EFI
and grubx64.efi match packaged signed images by hash; UUID config targets existing
root. Vendor-prefix config also retained. fstab adds ESP mount. Package audit and
GRUB syntax pass. BIOS loader remains; no laptop NVRAM changes. Cleanly unmounted.
Prepared for UEFI including signed loaders; actual ASUS/Secure Boot acceptance pending.
