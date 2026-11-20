# PPC32 boundary pass: failing cube submission

Reviewed the exact deployed combined source, not an assumed upstream tree. No hardware workload or algorithm change in this pass.

| Shared boundary | Actual producer / consumer | Result |
|---|---|---|
| GFX IB | amdgpu_cs_flush serializes each completed chunk with util_cpu_to_le32; amdgpu_cs_pass2 marks the GFX IB is_le; gfx_v8_0_ring_emit_ib_gfx chooses swap0 | Paired. Captured main chunk canonical/published bytes matched in the failed trial. No second conversion justified. |
| Auxiliary COMPUTE IB | Mesa explicit-LE predicate excludes COMPUTE; gfx_v8_0_ring_emit_ib_compute chooses swap2 when is_le=false | Native storage paired with hardware swap. Do not serialize without changing paired fetch mode. |
| Descriptor tables | si_upload_descriptors -> util_memcpy_cpu_to_le32 | Existing explicit conversion. CPU descriptor arrays stay native. |
| Vertex descriptors | inline PM4 stays native until IB publication; normal and draw_vertex_state spilled writers converge on util_cpu_to_le32 loop | Both alternate writers covered. An isolated memcpy higher in function is not an unconverted publication. |
| Shader instructions | upload_binary_raw copies native code, resolves native symbol words, converts exec_size/4 words with util_cpu_to_le32 | Explicit conversion before upload. Raw constant/marker tail separate. |
| Shader transfer | post_upload_binary -> si_cp_dma_copy_buffer -> si_emit_cp_dma emits split64 addresses; RAW_WAIT first copy and CP_SYNC final copy; outer IB conversion applies to command words | Copy source/destination payload swap fields remain0; bytes are already serialized. Destination bytes still not captured. Instrumented candidate compares exact destination bytes before drawing; GCC14 build passed, hardware test pending. |
| Fence return | gfx_v8_0_ring_emit_fence_gfx sends split seq words through shared ring writer; Mesa amdgpu_fence_wait converts util_le64_to_cpu | Existing explicit return decode. No new swap justified. |
| Descriptor report return | si_log_chunk_desc_list_print dereferenced GPU LE words as native and memcmp-compared with native backup | Confirmed missing decode; candidate now uses util_le32_to_cpu into a native temporary before formatting/comparison. GCC14 build passed. Diagnostic correction only. |

Known shader marker tail: ACO emit_program computes exec_size before five native0xbf9f0000 disassembler markers. Existing upload converts executable prefix only, leaving main-shader marker tail native while epilog exec_size includes its markers. Physical captures demonstrate the difference. Markers follow s_endpgm and source describes them as UMR disassembly markers; this is not evidence that the draw fault is caused by them. Do not turn it into an unsubstantiated rendering fix or blindly swap constant data.

The current fault is at byte0x02c00000, immediately beyond shader BO0x02a00000..0x02bfffff. Program base and CPU-side terminating instruction are valid in the capture. Intended submission bytes and destination bytes are distinct boundaries. The pending readback must classify that distinction before attributing a missing or duplicate conversion to the shader copy.
