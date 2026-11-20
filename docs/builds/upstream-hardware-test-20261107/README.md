# Clean upstream kernel hardware test preparation

2026-11-07: corrected GCC14 libgcc/glibc rebuilds completed exit0 on R730.
The live A1222 was still running6.12.113-tabor-modular, no loaded modules.
All21 installed firmware hashes match the pinned new-module requirements.
The staged archive and every payload file passed SHA256 checks. USB serial
03001919041721081205 was checked before writes.

Installed the separate42-module7.3.0-rc6-tabor-upstream-001 directory without
replacing old modules. Backed up old kernel on FAT at
boot/uImage-modular.rollback-6.12 and under
/root/upstream-clean-20261107-001/rollback/uImage-modular; both verified against
6c289f999b9cc707d519489d417d00d68a3e722c81c0abad1a05685271ac12c9.
Activated new boot/uImage-modular by staged copy, hash check, rename, sync and
readback. New SHA7377e17e308cbe6902aed0747cf8cb3870c8672d1d45e27e7cf7856b9a1b0270.
boot.scr, DTB and uRamdisk-fw hashes remain unchanged. FAT unmounted cleanly.
Raw command/result and manifest evidence are adjacent. No reboot or driver bind
has happened in this preparation step.

The user requested the new kernel/GPU hardware test before desktop image work.
The unresolved7.3 QEMU two-core startup limitation was disclosed before
activation; this is a physical experiment, not passed SMP validation. Boot
using the existing saved Linux entry. If it fails, restore the verified old
kernel file from the FAT rollback copy (same old loader/script/load addresses).
No U-Boot environment or firmware flashing was performed.

Next: verify new release/CPU count/network/root and SSH; hold AMDGPU until an
off-board log capture is ready and USB root can be protected read-only. One
bounded first bind; no repeated unload/reload after a failed initialization.
Kernel boot, local console, DRM scanout and GPU acceleration remain separate gates.

## First physical attempt and single-core follow-up

The VLC snapshot shows successful legacy checksums, decompression, ramdisk
relocation to2fe01000 and DTB relocation to03ffa600, ending at Loading Device
Tree ... OK. The usual SSH address never returned. This does not establish
that AMDGPU executed or identify the precise early startup failure. Existing
QEMU secondary-CPU failure motivates a maxcpus=1 single-variable experiment.

With SanDisk back on laptop, verified serial03001919041721081205, boot files
and old-kernel rollback hash. Root inspected read-only with noload; no repair
or root writes. Kernel config has GIANFAR built-in. Created separate scripts
using R730 mkimage, checked header/data CRCs and SHA256, installed only new
boot-singlecore.{cmd,scr} and boot-rollback.{cmd,scr}, synced/read back, and
unmounted both partitions. The original boot.scr hash is unchanged. Scripts
and artifact hashes are adjacent; no environment is saved.

At U-Boot prompt, single-core test:

```
usb reset
fatload usb 0:1 0x09000000 /boot-singlecore.scr
source 0x09000000
```

For the verified old6.12 kernel instead, use boot-rollback.scr in the fatload
line. Single-core test is not yet run. Existing saved Linux entry still invokes
the unchanged normal script; it does not select the single-core variant.

## Build/configuration assurance review

User challenged whether compile success established a correct board build. It
does not. Working6.12 and candidate7.3 tabor.c are byte-identical (SHA256
1b4e9b97291266f8af33c5c253a6595ae68dcf0756774c1ee6c046e2f83dafc5),
as is their compiled DTB. Kbuild/modules and U-Boot payload/CRC verification
passed, but the kernel remains unqualified on hardware. The candidate is AMD
drm-amdgpu-next7.3-rc6, not the frozen Debian6.12 package baseline.

Configuration comparison identifies PREEMPT_NONE/PREEMPT_NONE_BUILD in the
working kernel versus PREEMPT_LAZY/PREEMPT_BUILD/PREEMPTION/PREEMPT_COUNT in
the candidate. New kernel/Kconfig.preempt restricts PREEMPT_NONE with
ARCH_NO_PREEMPT and defaults lazy where supported: this is an upstream semantic
change, not proof that setting an obsolete option will restore old behavior.
No evidence yet establishes it as the boot failure. CPU/SMP/KUAP/HIGHMEM and
GIANFAR essentials have no unexplained direct value change in the scoped audit.
The maxcpus=1 script tests secondary bring-up only; it cannot certify all early
boot behavior. Keep the known-working6.12 board kernel as accepted baseline.

## User-selected single-core physical attempt

User reported booting the separate7.3 single-core option. Subsequent SSH probes
returned no route to host. VLC snapshot vlcsnap-2026-11-07-15h08m30s702.png
again shows successful checksums/decompression/ramdisk and DTB relocation,
ending Loading Device Tree ... OK without visible Linux output. Cmdline and
CPU count could not be verified from Linux, so this does not conclusively
exclude an SMP issue. No observed improvement and no AMDGPU bind. Stop this
experimental hardware detour and return to verified6.12 using boot-rollback.scr.
The frozen Trixie baseline and updated userspace/compiler work remain primary.

Verified rollback boot: physical A1222 returned on6.12.113-tabor-modular,
CPUs0-1 online, taint0, no modules. Restored normal boot/uImage-modular from
verified6.12 copy, preserving experimental image as boot/uImage-upstream-7.3.
Original boot.scr hash unchanged. Initial unmount failed because the update
shell was still inside the mount; after shell exit, separate unmount succeeded.
Corrected retained cleanup trap to cd / before unmount. No filesystem repair,
GPU load, userspace install or firmware change. Normal saved Linux boot now
selects the working6.12 again. Separate single-core script currently refers to
the normal kernel filename; its7.3 experiment is finished and should not be
reused as evidence of7.3 after this default restoration.
