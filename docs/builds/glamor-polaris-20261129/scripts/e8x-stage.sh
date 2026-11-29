#!/bin/sh
# glamor fault: stage the /e8 chroot plus the Xorg/glamor overlay on a freshly booted A1222 (kernel 020).
# Run from the Windows side. Pulls each artifact from the replica and streams it over ssh; writes only
# under /e8 (its own tmpfs) on the board.
set -e
O="-i $HOME/.ssh/a1222_linux -o UserKnownHostsFile=$HOME/.ssh/known_hosts_a1222 -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=10"
B="ssh $O ${A1222:-root@a1222}"; W=/srv/data1/tabor-build/work/e8
rp() { MSYS_NO_PATHCONV=1 wsl.exe -d tabor-trixie -u root -- cat "$1"; }
$B 'mountpoint -q /e8 || { mkdir -p /e8; mount -t tmpfs -o size=800m,mode=755 tmpfs /e8; }; uname -r'
rp $W/e8-root.tar | $B 'tar -C /e8 -xf -'
rp $W/runs/xorg-001/xorg-overlay.tar | $B 'tar -C /e8 -xf -'
rp $W/runs/efl-003/stage/usr/lib/libecore_x.so.1.28.1 | $B 'cat > /e8/usr/lib/libecore_x.so.1.28.1'
for p in x8-redirect x8-shot x8-elm x8-dnd; do rp $W/$p | $B "cat > /e8/usr/bin/$p; chmod 755 /e8/usr/bin/$p"; done
# The overlay's /opt/a1222-gl-spe3/lib also holds the GL bundle's own glibc (glibc-002 package). With
# Xorg's rpath first, that libc.so.6 would load beside the chroot's ld.so.1 (SDK sysroot glibc) and
# crash in dl_iterate_phdr; keep only the libraries the chroot does not have (Mesa, libdrm).
$B 'cd /e8/opt/a1222-gl-spe3/lib && for f in *; do { [ -e /e8/lib/$f ] || [ -e /e8/usr/lib/$f ]; } && rm -f $f; done; true'
$B 'cp /bin/busybox /e8/bin/busybox; chroot /e8 /bin/busybox --install -s /bin
for m in dev proc sys; do mountpoint -q /e8/$m || mount --rbind /$m /e8/$m; done
mkdir -p /e8/etc/X11; cat > /e8/etc/X11/xorg.conf <<XC
Section "ServerFlags"
    Option "AutoAddDevices" "false"
    Option "AllowEmptyInput" "true"
EndSection
Section "Device"
    Identifier "rx550"
    Driver "modesetting"
    Option "kmsdev" "/dev/dri/card0"
    Option "AccelMethod" "glamor"
EndSection
XC
chroot /e8 /bin/sh -c "dbus-uuidgen --ensure 2>/dev/null; ls -la /usr/bin/Xorg /opt/a1222-gl-spe3/lib/libEGL.so.1"; df -h /e8 | tail -1'
