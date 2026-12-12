# Tabor SATA Linux: e2e-028 (L2 as cache instead of firmware SRAM; 60 kHz audio), falling back to e2e-027.
sata init
setenv bootargs root=PARTUUID=a1221125-03 rootfstype=ext4 rootwait rw init=/sbin/init console=ttyS0,115200 console=tty0 panic=0
if fatload sata 0:1 0x04000000 /boot/e2e-028/uImage; then
 if iminfo 0x04000000; then
  if fatload sata 0:1 0x08000000 /boot/e2e-028/tabor.dtb; then
   echo Booting e2e-028; bootm 0x04000000 - 0x08000000
  fi
 fi
fi
if fatload sata 0:1 0x04000000 /boot/e2e-027/uImage; then
 if iminfo 0x04000000; then
  if fatload sata 0:1 0x08000000 /boot/e2e-027/tabor.dtb; then
   echo Booting e2e-027 fallback; bootm 0x04000000 - 0x08000000
  fi
 fi
fi
echo SATA Linux boot failed or returned; run linuxboot_usb for USB recovery.
