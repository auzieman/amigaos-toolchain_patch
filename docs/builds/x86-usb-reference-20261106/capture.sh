#!/bin/sh
set -u
out=/var/log/a1222-x86-reference/$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$out"
uname -a > "$out/uname.txt"
cat /proc/cmdline > "$out/cmdline.txt"
lspci -nnk > "$out/lspci.txt" 2>&1
lspci -vvnn > "$out/lspci-verbose.txt" 2>&1
dmesg > "$out/dmesg.txt" 2>&1
journalctl -b --no-pager -k > "$out/kernel-journal.txt" 2>&1
modinfo amdgpu > "$out/amdgpu-module.txt" 2>&1
cat /proc/fb > "$out/framebuffers.txt"
ls -l /sys/class/drm > "$out/drm.txt" 2>&1
for f in /sys/class/drm/card*-*/status; do
 test -f "$f" && printf '%s: %s\n' "$f" "$(cat "$f")" >> "$out/connectors.txt"
done
find /usr/lib/firmware/amdgpu -name 'polaris11*' -type f -exec sha256sum '{}' + > "$out/firmware-sha256.txt" 2>&1
dpkg-query -W > "$out/packages.txt"
ip -brief address > "$out/network.txt" 2>&1
printf '%s\n' "$out" > /var/log/a1222-x86-reference/latest
sync
printf 'Captured x86 GPU reference: %s\n' "$out"
