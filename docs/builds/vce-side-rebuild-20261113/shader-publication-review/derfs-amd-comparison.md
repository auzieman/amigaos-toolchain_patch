# Derfs / AMD contract comparison

Sources: contributor ac85909, AMD GCN3 ISA rev1.1 chapter13 (PDF page285), retained AMD PAL gfx6CmdUtil.cpp BuildDmaDataInternal and BuildIndirectBuffer, exact015 kernel and combined Mesa source.
AMD reference: https://gpuopen.com/download/AMD_GCN3_Instruction_Set_Architecture_rev1.1.pdf

Derfs changed both ring membership and separately generated VCE message IBs. Ring conversion does not recursively serialize referenced memory. This is the important comparison for GL, not merely the presence of cpu_to_le32 somewhere in the call chain.

AMD specifies little-endian memory/register ordering. PAL builds split addresses LowPart then HighPart and zero-initializes DMA swap fields. A PPC implementation must serialize each command word while preserving packet word order. Reversing the order of two explicitly split address dwords is not required or justified. DMA byte-copy data has its own format; the command-fetch swap does not establish payload encoding.

Additional bypass review: kernel amdgpu_ring_write_multiple delegates each dword through amdgpu_ring_write for software-LE rings. Thus its memcpy fallback is not an uncovered native bulk write in the active GFX/COMPUTE/VCE ring contract.

Remaining candidates, not established causes:
1. Shader destination differs from serialized staging source, or fetch sees stale/different bytes. Existing shader capture stops before DMA; a correct source dump does not close the producer-to-consumer loop. Readback candidate measures the actual destination through a transfer, which may alter timing/cache state.
2. Descriptor target data must be distinguished from descriptor table words: normal/color tables have LE stores and native vertex floats have shader byte conversion. Physical descriptor/constant payload bytes have not been independently retained with the current capture. Correct PM4 pointer values alone do not qualify those objects.
3. Auxiliary IB/preamble/chain paths must match their own fetch settings. Native compute first-level swap2 and explicit-LE GFX swap0 are intentional different pairings. The current capture only retains GFX IBs; it does not establish every auxiliary publication. Chained native-BE fetch fix is built but the failing main IB is single-chunk.
4. Shader binary contains a mixed-format tail: assembler appends five native instruction-shaped disassembler markers after exec_size, then raw constant bytes. Upload converts only exec_size. Physical main-shader marker bytes are consequently reversed relative to epilog markers. Markers occur after s_endpgm; no evidence they cause this fault. Do not blindly swap the entire tail because constants are a separate object.

No new universal swap, high/low address reversal, or GPU algorithm rewrite follows from this comparison. No hardware execution or additional rendering-fix claim in this pass.
