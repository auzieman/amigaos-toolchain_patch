set -eu
bb=/sbin/busybox-modules
[ "$(cat /sys/bus/usb/devices/1-1.4/serial)" = 03001919041721081205 ]
[ "$(uname -r)" = 6.12.113-tabor-modular ]
mkdir -p /mnt/restore-default-boot
mount -t vfat -o rw,nosuid,nodev,noexec /dev/sdb1 /mnt/restore-default-boot
trap 'cd /; umount /mnt/restore-default-boot' EXIT
cd /mnt/restore-default-boot
hash() { $bb sha256sum "$1" | $bb cut -d ' ' -f 1; }
[ "$(hash boot.scr)" = e5905665216e170cb4c6af4954f8ebee35810dc3427606bac9d485703f6d184d ]
[ "$(hash boot/uImage-modular)" = 7377e17e308cbe6902aed0747cf8cb3870c8672d1d45e27e7cf7856b9a1b0270 ]
[ "$(hash boot/uImage-modular.rollback-6.12)" = 6c289f999b9cc707d519489d417d00d68a3e722c81c0abad1a05685271ac12c9 ]
[ ! -e boot/uImage-upstream-7.3 ]
cp boot/uImage-modular boot/uImage-upstream-7.3
[ "$(hash boot/uImage-upstream-7.3)" = 7377e17e308cbe6902aed0747cf8cb3870c8672d1d45e27e7cf7856b9a1b0270 ]
cp boot/uImage-modular.rollback-6.12 boot/uImage-modular.next
[ "$(hash boot/uImage-modular.next)" = 6c289f999b9cc707d519489d417d00d68a3e722c81c0abad1a05685271ac12c9 ]
sync
mv boot/uImage-modular.next boot/uImage-modular
sync
[ "$(hash boot/uImage-modular)" = 6c289f999b9cc707d519489d417d00d68a3e722c81c0abad1a05685271ac12c9 ]
[ "$(hash boot.scr)" = e5905665216e170cb4c6af4954f8ebee35810dc3427606bac9d485703f6d184d ]
echo DEFAULT_6_12_RESTORED_AND_VERIFIED
