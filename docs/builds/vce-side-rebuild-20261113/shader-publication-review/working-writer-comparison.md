# Working writers versus the failing cube

| Working reference | Cube equivalent | Direct comparison |
|---|---|---|
| Derfs amdgpu_vce_encode_ib: loop over length_dw and cpu_to_le32 each native message word | Mesa tabor_serialize_gfx_ib: loop over completed cdw and util_cpu_to_le32 each native command word | Equivalent serialization pattern already present. |
| VCE ring software-LE plus hardware swap0 | GFX ring software-LE; userspace GFX is_le=true; gfx_v8_0_ring_emit_ib_gfx selects swap0 | Equivalent paired fetch contract already present. |
| Kernel gfx_v8_0_ring_test_ib uses amdgpu_ib_set_value for each packet word | Mesa constructs native packets then serializes all completed chunks once | Different placement, same intended stored-word contract. |
| Kernel test writeback read uses le32_to_cpu | Mesa user fence wait uses util_le64_to_cpu | Both explicit native decode at correct width. |
| Working shared ring single-word encoder | amdgpu_ring_write_multiple uses per-word shared encoder for software-LE ring | Bulk fallback is guarded; no missing swap there. |
| Native descriptor backup versus GPU-visible serialized data | si_log_chunk_desc_list_print previously read GPU data as native | Confirmed missing diagnostic decode. Correction compiled in isolated candidate; not a render fix. |
| Kernel test packet references writeback destination | Cube commands reference shader code, constants, descriptors, vertex data, color target | References are additional independent payload contracts, not recursively covered by command-word serialization. |

Important coverage fact from the actual source: gfx_v8_0_ring_test_ib submits a five-dword WRITE_DATA packet containing0xdeadbeef and validates writeback/fence. It executes no vertex shader. Its success establishes the command/writeback encoding path, not the shader-upload payload path. This is a coverage distinction, not a reason to abandon the same endian-correction pattern.

No justified additional cpu_to_le32 site was identified in the compared main-IB writers. The unverified producer/consumer link remains staging shader bytes -> CP-DMA destination -> instruction fetch. The built shader-publication candidate compares the destination before drawing. No physical draw was run in this comparison pass.
