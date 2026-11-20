# Candidate015: Mesa → kernel → GPU VM review

Reviewed exact R730 e2e-usb-20261113-015 source and retained f2f-contract Mesa source. No new board workload, boot selection, driver reload or experimental encoding change in this pass.

## Boundary ledger

| Boundary | Owning source/functions | Representation and finding |
|---|---|---|
| Mesa descriptors | si_descriptors.c: si_upload_descriptors, si_upload_const_buffer | CPU-owned descriptors remain native; shader-fetched table and uploaded user constants use util_memcpy_cpu_to_le32. Converting native bookkeeping would be incorrect. |
| Mesa vertex input | si_state_draw.cpp: si_upload_and_prefetch_VB_descriptors | Inline descriptors remain native PM4 until IB publication. Spilled table entries converted to LE32 separately. Provisional-key bug corrected in isolated runtime. |
| Mesa instructions | si_shader.c: upload_binary_raw | Native executable words relocated first, then LE32 serialization; constant bytes separate. Hardware uploads match offline fixture, but that is not an independent semantic oracle. |
| Submission chunks | amdgpu_cs.c: parser pass1 | Native UAPI chunk headers copied from user memory; chunk pointer array uses u64_to_user_ptr. These are host pointers, not GPU addresses and not GPU-LE payload. |
| VA ioctl | amdgpu_gem.c: amdgpu_gem_va_ioctl | GPU VA, BO offset, size and resulting flags retain uint64_t. BO handle resolves within calling file's VM. Map creates software mapping; delayed update can defer actual PTE publication to CS processing. |
| Byte VA → page interval | amdgpu_vm.c: amdgpu_vm_bo_map and mapping records | Mapping start/last are page indices, not byte addresses. A 32-bit index supports 44-bit byte VA with 4KiB pages; the trace event's long fields alone are not evidence of truncation. |
| Actual user-VM updater | amdgpu_vm.c: amdgpu_vm_manager_init | Non-X86_64 branch sets vm_update_mode=0; userspace uses SDMA updater. CPU-writer review alone would miss the actual path. Kernel IB init tests do not establish user VM mapping acceptance. |
| VRAM PTE updates | amdgpu_vm_sdma.c: amdgpu_vm_sdma_set_ptes | count<3 selects SDMA_WRITE; larger sets use GEN_PTEPDE. Low/high address and flags words explicit. |
| System-memory PTE updates | amdgpu_vm_sdma.c: amdgpu_vm_sdma_update | pages_addr DMA lookup yields u64; tail payload is LE64. SDMA_COPY copies those bytes without source/destination swap. The payload is outside the executed command stream: do not swap it again based on IB hardware swap. |
| SDMA command interpretation | sdma_v3_0.c | BE ring/RPTR and IB hardware swap enabled. Commands stored native, distinct from raw COPY source data. Extracted exact COPY/WRITE/GEN emitters pass576 native and576 GCC14/SPE cases. |
| Mapping completion → gfx | amdgpu_cs.c: amdgpu_cs_vm_handling | Updates submitted BO mappings, synchronizes last_pt_update fences, updates PDEs, synchronizes vm last_update, supplies job vm_pd_addr. SDMA commit sets DONT_PIPELINE on exported VM-update fences. Source contains ordering, but its actual runtime completion remains unmeasured. |
| CPU writer, secondary path | amdgpu_gmc_set_pte_pde / amdgpu_vm_cpu_commit | writeq is a Linux I/O accessor, not plain native u64 assignment; commit contains mb and HDP flush. Not the default userspace updater here. |

## What is established

The source-level SDMA packet constructors preserve split64 addresses/flags in576 cases on native and actual GCC14/SPE compiler execution under QEMU. Cases cover1/2/3/512 entries, >4GiB addresses and high flags. The packet consumer and COPY-memory behavior are modeled; this is not hardware PTE readback, scheduling, DMA coherency or mapping proof. Tests and exact source/header/SDK hashes are retained in vm-sdma-contract-result.json.

No justified new endian fix was found in those constructors. No broad swap, forced DMA mask, timeout extension, VM-mode override or feature disable was applied.

## Remaining discriminating evidence

The fault page0x2c00 corresponds to byteVA0x02c00000. Need the actual user's VM map, mapping updates, SDMA PTE writes and VMID flush around that address before interpreting it as a bad shader-derived address versus a missing/stale mapping. Kernel tracepoints exist in015 and were verified read-only. Prepared run-cube-vm-offscreen-003.py uses a separate trace instance and off-board stream for map/unmap/update/mapping/BO-CS, set/copy PTE, VMID-grab, VM flush and scheduler events. It retains per-CPU overrun statistics and rejects post-reset preflight. Not executed.

This avoids dependence on Mesa's known process-line fault-parser bug. A trace records intended update operations, not actual page-table memory bytes. If mapping and publication look correct, the next boundary is actual PTE contents/visibility or descriptor-derived addressing; do not claim the trace alone proves hardware correctness.

## Second source pass before reboot

Checked SDMA COPY tail source address: ib gpu_addr plus num_dw_left*4, while num_dw_left counts dwords. PTE destination adds the BO's GPU offset exactly once. Tail is not executed as IB commands. VI page-directory base register receives pd_addr>>12; supported40-bit directory address fits after shifting. Page walker uses64-bit cursor/address/increment arithmetic; no demonstrated truncation at fault page0x2c00. VMID decisions compare owner/PD, update sequence and flush fences. No experimental PTE or TLB modification applied.

Auxiliary COMPUTE has a different valid first-level contract: Mesa's explicit-LE opt-in is GFX-only; kernel compute emitter leaves ib is_le=false and sets native-BE fetch swap bits2. Do not extend serialization alone without changing its paired fetch contract.

Found a separate chained-IB gap: Mesa chain writer emits low VA with zero fetch-endian bits. For native-BE gfx/compute (not explicit-LE gfx), the next chunk would be fetched under an encoding different from the kernel's first-level native-BE selection. Prepared fix-native-be-chained-ib-fetch.patch explicitly preserves native-BE fetch swap on PM4 chain links, leaving explicit-LE and non-BE streams unchanged; restricted to GFX/COMPUTE. A12-case decision model executes native and GCC14/SPE/QEMU, preserves address bits and detects3 legacy native-BE mismatches. It does NOT execute the complete Mesa chain writer or GPU; patch is not built/deployed. Our failing GFX capture is one chunk1728bytes, so this finding does not explain its VM fault. Retained as separate reviewable candidate, not folded into the pending hardware VM trace.

Also examined cached GTT command allocation and kernel TTM cache selection. This requires actual platform coherency evidence before changing cache policy; no cache-policy tweak or global swap was made. Next useful board action remains pre-submission map/PTE/VMID trace on a fresh boot.
