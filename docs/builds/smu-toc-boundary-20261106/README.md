# Shared SMU7 TOC serialization boundary candidate

Experiment0004-smu7-serialize-transfer-toc.patch keeps host SMU_Entry/TOC unchanged,
including its BE field ordering, and explicitly emits a fixed LE wire struct at the
single memcpy_toio boundary in smu7_request_smu_load_fw. Other SMU families retain
their existing behavior. All12 entries converted;28-byte entry/344-byte table build
assertions. Host-endian counters remain host-endian until serialization. No tty,
PCI mapping or firmware file changes. Based on historical BE transfer-layout finding,
implemented as a local wire encoder instead of modifying shared struct definitions.

Actual encoder and existing header tested with native x86 gcc and freestanding
big-endian PPC executable under qemu-ppc on R730:344 bytes identical, receipt here.
This test validates endianness/layout, not GPU or SPE execution. Constrained fresh
ordered kernel/module build smu-toc-20261106-001 completed exit0. Config and
Module.symvers compare byte-identical to accepted physical modular kernel.
Module SHA2565d01f7587925f8ba20ce915c71e33333e919fd23e29e8e934ec3de5a510011cf.
Installed only in memory during trial, installed module tree/boot files unchanged.

Warm physical trial: screen signal change reported, no framebuffer or driver bind.
No SMU startup diagnostic sequence: already-running-state predicate skips bootstrap.
Mailbox replies remain0 after preceding secondary-load failure; eventually secondary
load fails again. Thus clean startup with this candidate remains untested. Do not
claim serialization disproven or a display fix. Full power cycle required next;
repeat of unchanged warm probe offers no additional evidence.

Candidate retained on board at /root/smu-toc-hardware-20261106-001/amdgpu-candidate.ko.
Next fresh-power trace should use that candidate and SHA above, with continuous kmsg
and narrow writes/nonzero replies. Preserve existing default files for recovery.
