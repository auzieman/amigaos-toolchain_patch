# Tabor audio machine module, Linux 6.12

The physical e2e-016 kernel already contained WM8776, SSI and PowerPC DMA,
but its snd-soc-tabor.0 platform device had no matching machine driver.

The preserved A-EON 5.4 patch's tabor.c is functionally the P1022 DS machine
driver with Tabor identity. This version uses the running 6.12.113 source's
p1022_ds.c with the Tabor identity, retaining upstream license and authorship.
It inherits current ASoC accessors and the void platform remove callback.
Playback/capture components are separately copied after the DAI-link copy;
otherwise both links share codec pointers and selecting the capture DAI also
changes the playback DAI. A platform alias supports normal module discovery.

Built externally against e2e-usb-20261113-016's exact generated headers and
Module.symvers, with its original digest-pinned compiler container. Original
kernel source and output were mounted read-only. See build-receipt.json for
hashes, compiler and vermagic target. The Makefile uses standard external Kbuild.

A genuine local Debian package installs the module under the exact kernel's
extra directory and runs depmod in postinst. Installed via APT, then loaded
with modprobe snd_soc_tabor. No reboot or boot-default change was required.

Physical result: card 0 sndsoctabor, playback wm8776-hifi-playback-0 and capture
wm8776-hifi-capture-1 registered. After udev settled, control/PCM devices were
0660 root:audio. dpkg audit was clean. Audible playback/capture and automatic
loading on reboot remain unverified; ALSA command-line utilities were absent.
This does not establish any fix for the EFL rendering problem.
