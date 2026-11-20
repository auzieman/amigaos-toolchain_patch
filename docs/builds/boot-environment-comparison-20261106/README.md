# x86 and A1222 boot-environment comparison

Compared real x86 /boot/config-6.12.94+deb13-amd64 with accepted R730
work/tabor-modular-20261105-003/output/.config (6.12.113-tabor-modular).
Full configs and selected option map retained here. x86 PID1 is systemd;
A1222 existing evidence identifies custom /init rescue root, not full Debian.

## Early visible terminal: measured distinction

Current held-driver x86 boot logs: EFI2.3.1 American Megatrends; efifb probes at
0.339s, maps1920x1080x32 firmware framebuffer at0xe0000000, console attaches by
0.343s. AMDGPU was absent until manual first-bind around41s. Therefore the early
terminal does not require successful SMU initialization or X/Mesa/userspace graphics.

x86 CONFIG_EFI/EFI_STUB/FB_EFI/SYSFB=y. A1222 U-Boot/DT path has none of these
and no registered firmware framebuffer in prior physical probes. Both kernels have
VT, VT_CONSOLE, FB, FRAMEBUFFER_CONSOLE and DRM_FBDEV_EMULATION=y.
PPC FB_FSL_DIU=y but DIU platform node was unbound in prior physical evidence;
configuration alone supplies neither board initialization nor framebuffer geometry.
Do not enable EFI flags and assume U-Boot suddenly provides EFI GOP information.
A valid simple-framebuffer handoff needs actual initialized hardware, mapped memory,
mode/stride/format and device-tree description; none has been established yet.

## Other consequential differences

x86 DRM_AMD_DC=y; PPC disabled, selecting legacy dce_v11_2 path in vi.c:2165-2173.
This merits display bring-up parity review, but pp_smu block precedes display block
in this source. No proof this switch causes or repairs protected SMU startup failure.

Both AMDGPU=m, FW_LOADER=y, PCI/MSI/SMP=y. PPC uses firmware-only early archive
and disk rescue root plus manual module loading; x86 uses Debian initramfs-tools,
udev/systemd module handling, packaged userland and getty. PPC has DEVTMPFS_MOUNT=y;
x86 mounts /dev through userspace. Neither config alone proves installed runtime state.
Identical selected Polaris firmware bytes are available on both. X/GL packages do not
perform the early kernel SMU upload. The PPC root still needs genuine Debian package
closure/session setup for workstation parity even after GPU initialization is fixed.

## Bounded next actions

Keep three gates distinct: (1) early firmware/DIU/simplefb console handoff;
(2) exact SMU reset/upload/mailbox transaction comparison with measured x86 trace;
(3) packaged Debian initramfs/udev/getty/desktop state and display path parity.
Do not treat console=tty0 alone as creating a framebuffer or missing browser/session
packages as a demonstrated SMU cause. No kernel settings or boot defaults changed
by this read-only comparison.

## User-directed parity baseline

Captured complete installed x86 reference:493 configured packages, empty dpkg audit,
no failed services. profiles/images/a1222-debian-parity.json defines required runtime
seeds, architecture substitutions and functional acceptance. Linked from existing
port-build-scope.json; no replacement dependency solver or floating version change.
Full reference inventory is evidence, not an instruction to rebuild x86 bootloaders
or install amd64 libraries into PPC. Target snapshot/foundation remain pinned.

R730 last package pipeline022 is completed-with-fallout, not a currently running
workstation build. Rechecked its retained fallout: libatomic development package
unpack/coinstallation blocks zlib root setup; patched glibc source specification
still required; other producers blocked on genuine target dependency closure.
Do not restart this unchanged batch or label a profile as a completed image.

Next gate is a Debian-configured powerpcspe base with genuine libc/Essential packages,
systemd/udev/module/firmware/network/login state and normal initramfs. Existing
package installation audit must pass, along with runtime service/mount tests; then
X/E/GL and physical PCI/SMU comparison. Console handoff remains board-specific.
The current rescue USB cannot satisfy parity by adding a few copied libraries.

## Kernel prerequisites and next physical transaction trace

Verified PPC DEBUG_FS, EVENT_TRACING, TRACING, FTRACE, PCI, PCI_MSI, VT,
VT_CONSOLE and FRAMEBUFFER_CONSOLE=y. SMC trace capture therefore does not require
a new kernel. Actual physical GPU bind trace still requires card back in A1222.
Prepared scripts/trace-ppc-smu-first-bind.sh, shell syntax checked only. It verifies
kernel/GPU/candidate hash, holds PCI matching while dependency modules/candidate load,
then captures selected index/data/access-control/mailbox reads+writes around first
bind. Records BAR resources and trace losses; installed module files unchanged.
Does not send ad-hoc mailbox writes, assert resets itself or use /dev/mem. Candidate
init uses its existing sequence. Log capture buffers16MiB per CPU, not laptop RAM.

Stock x86 PCI evidence: memory decoding and bus mastering enabled, D0, MSI enabled,
ASPM disabled, BAR5 register aperture256KiB at0xf7e00000, DMA masks40bits.
PPC successful enumeration alone does not qualify the translated MMIO aperture.
AMDGPU source uses full pci_resource_start(BAR5) in ioremap; printed lower32-bit
MMIO base in old logs is not itself evidence of actual pointer truncation.
SMU upload/mailbox here are MMIO and polled; they do not require a VESA mode or
userspace terminal libraries. tty/fbcon still require real framebuffer registration.
