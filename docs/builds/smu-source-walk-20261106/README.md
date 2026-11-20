# Cross-platform SMU startup source walk

Baseline: Linux 6.12.113, R730 work/tabor-modular-20261105-003/source,
accepted PPC32 modular configuration. No kernel, module or boot changes in this pass.

## Boundaries reviewed

1. amdgpu_cgs.c: firmware selection uses ASIC/revision and requested hard/soft key,
not an x86/PPC alternative SMU program. Header fields at lines 438-446 are decoded
with le32_to_cpu; kptr references the raw payload. Physical diagnostics confirm
polaris11_k_smc.bin, offset 256, 129972 bytes, start 0x20000.
2. smu7_smumgr.c:454: upload sets INDEX_11 to 0x20000, enables auto increment,
then native uint32 loads feed DATA_11. This is a concrete host-endian divergence.
The hardcoded destination equals this selected firmware header destination.
3. amdgpu_cgs_write_register -> WREG32 -> amdgpu_device_wreg:756 -> writel
for the in-range mapped register branch. The range branch must still be checked
against runtime rmmio_size; source analysis alone does not observe physical writes.
4. arch/powerpc/include/asm/io.h: __do_writel uses out_le32; BE out_le32 uses
stwbrx. Its assembly includes sync and a compiler memory clobber, with mmiowb
pending tracking. Linux is not simply missing all Amiga-style ordering. No extra
barrier is justified merely because the SDK helper spells sync/eieio differently.
5. vi.c:323/335: SMC indirect access takes smc_idx_lock, writes INDEX_11 then
reads/writes DATA_11 through NO_KIQ accessors. Upload writes the same index/data
registers directly with auto-increment rather than one locked call per word.
Concurrent access during upload has not been demonstrated or excluded by this walk.
6. polaris10_smumgr.c:200: protected startup asserts reset, uploads, clears status,
enables clock, releases reset, waits for interrupt-enabled, sends Test with argument
0x20000, waits DONE and checks PASS. No architecture branch appears in this sequence.
7. smu7_smumgr.c:166: message routine logs non-success responses but returns zero;
protected startup also discards wait/test return values. This is an observability/error
propagation weakness, not evidence of the underlying hardware failure's cause.

## Executed model

scripts/trace-smu-upload.py ran on R730 against the exact cached firmware.
It models native word loading and LE writel serialization; it does not execute
compiled x86/PPC kernel code, PCI hardware or SMU firmware. Result: 28649 of 32493
baseline BE upload words differ from x86; explicit LE decoding matches all 32493.
See upload-model.json for hashes. Existing LE candidate hardware trial still failed,
so numerical equivalence alone is not a complete fix.

## Amiga and historical reference limits

SDK PCI I/O conversion settings are not automatically mapped-MMIO settings.
Radeon resource inline volatile accesses and fences are not the RadeonRX SMU source.
Historical transfer-table/AVFS fixes mostly address later phases and must not be
credited with resolving a failure before SMU startup completes. Current Atom
parameter interpreter already uses LE loads/stores; old swaps need semantic review.

## Next discriminating instrumentation

While reset remains asserted, disable upload auto-increment, read back the uploaded
SMC SRAM using the existing indirect access convention, compare every word against
the explicit-LE source, and retain mismatch count/first mismatch plus a bounded prefix.
Preserve/restore indirect access state and serialize against other users. Establish
read semantics from smu7 SRAM helpers before implementing this; no arbitrary /dev/mem.
Then capture reset/clock and message argument/register readbacks around the existing
sequence. Never bypass protected-mode authentication. A clean-power trial remains
separate from already collected warm module tests.

## Follow-up firmware and readback pass

Fetched upstream https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/amdgpu/polaris11_k_smc.bin
on 2026-11-06: 130228 bytes, SHA256
0224af84c74efe8a437ccac8c45f534bca8127ff532cef711ce7157c2ac9bd52,
identical to selected cached/installed file. Mutable upstream URL is an observation,
not a new build pin. Replacing that file from current upstream changes nothing.

smu7_copy_bytes_to_smc explicitly assembles MSB-first table words; pp_endian.h
uses cpu_to_be32/be32_to_cpu. Firmware upload and table serialization are distinct.
Prepared experiments/0003-smu7-upload-readback-diagnostics.patch on top of combined
LE+diagnostics source. It compares direct register readback with LE firmware words
while reset is asserted, logs only counts/first mismatch, restores index/access
registers. Does not use the BE table-copy helper, bypass authentication or change
startup conditions. Not compiled/deployed: indirect access serialization, readback
availability in protected mode and timing impact still require review. A mismatch
could indicate read restrictions as well as upload corruption; do not overinterpret.
