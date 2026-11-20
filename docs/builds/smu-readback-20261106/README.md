# Physical SMU firmware readback trial

2026-11-06, real A1222, 6.12.113-tabor-modular, Polaris11 1002:67ff.
R730 candidate work/smu-readback-20261106-001, container tabor-smu-readback-build-001
completed exit 0 with 4 CPUs/6 GiB, network disabled. Tools image
sha256:2781e11839beffa351f8c411d71b7e2bd1ae0336d24c60b407778c3350dd9da0.
Fresh ordered source contains board patches, startup diagnostics, explicit LE upload
and 0003-smu7-upload-readback-diagnostics.patch. Prior reference source/output intact.
Full modules build succeeded. Configuration byte-identical (SHA256
7effb33413cbb4ab6dcda93563c2600f1948f9764387df70cd016883892fdaec)
and Module.symvers byte-identical to the running modular kernel reference.
Module SHA256 de95346d630f545a15e0e1a73ec14831327dcb3b13b8d792264287bf73e253b6,
verified before and after transfer to target. Installed module tree/boot files unchanged.

## Actual result

One warm module replacement, continuous /dev/kmsg capture. Firmware selected:
polaris11_k_smc.bin, version 0x1800, start 0x20000, 129972 payload bytes.
After upload, auto increment disabled, index/data register reads performed before
reset release; saved index/access state restored. No direct physical-memory access,
SMU authentication bypass or firmware flash.

SMU_READBACK words=32493 mismatches=32493 first_offset=00000000
expected=35771e80 actual=aaaa5555.

Only mismatch count and first mismatch were captured; do not claim every returned
word was aaaa5555. The same value appears in earlier FIRMWARE_FLAGS diagnostics,
which is a lead, not proof of aliasing. Readback spans approximately 59 milliseconds
between upload diagnostic and result (kernel timestamps), not a timing-neutral test.
SMU status/response remain zero, startup fails, device probe -22, no framebuffer.
No driver binding. SSH remains functional and same kernel continues running.

## Interpretation and next boundary

The test does not establish successful SRAM contents or a byte swap root cause.
Every comparison failing including a recognizable pattern warrants checking protected
SMU read visibility and effective indirect index/autoincrement/reset state. Existing
read_smc_sram_dword uses the same index/data access convention but its existence
does not establish visibility during this protected/reset stage. No claim that upload
was definitely discarded or that silicon is defective. No cold-power test performed.

Before further patching, examine read/write restrictions and explicitly capture
index/access/reset values and bounded address samples. An x86 control at this same
protected startup point could establish whether such readback is meaningful on this
card. Card removal is a user hardware operation; do not remove while powered.
