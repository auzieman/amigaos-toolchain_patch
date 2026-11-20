# ACO native constant-data decode correction

## Source contract

Unmodified nir_opt_large_constants.c write_const_values stores16/32/64-bit values via native typed assignments. Its read_const_values reads those same native types. aco_instruction_selection_setup.cpp copies shader->constant_data unchanged into program constant_data; aco_assembler.cpp appends it unchanged after executable code/markers. upload_binary_raw serializes only the executable prefix, leaving constant bytes untouched. visit_load_constant in aco_instruction_selection.cpp performs a GPU buffer load without a native-host decode. Therefore typed BE constant bytes are consumed as LE numeric words without the required translation.

fix-aco-native-constant-loads.patch corrects the receiving side for BE OpenGL ACO. Compilation uses cloned NIR and inserts scalar-width decode after load_constant:8bit unchanged,16bit reverses2bytes,32bit reverses4bytes,64bit reverses both dwords and their order. It preserves raw constant storage, mixed-width layouts and original/cached NIR. No changes to native CPU bookkeeping or GPU rendering algorithms. LE and non-OpenGL paths retain existing behavior. Clones remain alive through binary/debug construction.

## Validation

Isolated R730 candidate work/mesa-native-constants-20261113-001 built successfully with the same pinned GCC14 SDK,2CPUs/6GiB. Offline SPE/QEMU qualifier constrained1CPU/2GiB passed compiler/loader gates on cube, existing RGB fixture (expected no-op pixel failures), and new dynamic32bit constant-array fixture. These are compiler/byte-contract checks, not GPU execution.

Direct baseline/corrected comparison: fragment upload268 ->420bytes; both contain the identical128-byte BE float constant payload; generated executable code changes with the decode pass. All three existing cube uploads remain byte-identical. Raw result retained in constant-contract-result.json.16/64bit branches compiled but not exercised by the GLES2 fixture; require dedicated qualification before broad acceptance. The current cube fixture contains no such constant array, so this patch is not presented as its timeout fix.

Nothing from this candidate has been deployed to the board. The previously staged shader-publication candidate and its fresh-boot readback test remain separate.
