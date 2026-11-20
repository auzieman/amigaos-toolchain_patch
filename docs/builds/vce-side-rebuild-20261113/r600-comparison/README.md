# Older Radeon comparison — 2026-11-13

Reference Mesa revision: 8550530e31686e43f1417396e4273a54d3306fe4 (downloaded source alongside this note). Compared against actual R730 mesa-compute-le-20261113-001 source; no source changes or hardware trials in this review.

* r600_state_common.c:3903 r600_colorformat_endian_swap explicitly returns NONE for COLOR_8_8 and COLOR_8_8_8_8: Mesa/pipe format conversion already accounts for endianness. Packed/scalar formats choose 8IN16 or 8IN32.
* r600_state.c:873-907 selects format, channel swap and endian together; texture descriptors also select endian at 694-767. Constant user buffers software-serialize LE32 at r600_state_common.c:1366; index fetch selects hardware 16/32 swap at 2986. No universal bus wrapper.
* Actual Polaris source si_state.c:2391 delegates to ac_init_cb_surface. ac_descriptors.c:1172 programs ENDIAN from ac_colorformat_endian_swap.
* Actual ac_formats.c:637 selects 8IN32 for COLOR_8_8_8_8 and 8IN16 for COLOR_8_8, unlike r600 array-format handling. This is an actionable contract difference, not yet proof the selections are wrong: trace the exact API/pipe format, export packing, texture/readback interpretation and hardware generation before changing it.
* si_clear.c:653 already disables BE fast clears. Our clear-only fixture therefore exercises fallback clear/readback paths; do not attribute the test to DCC fast-clear metadata.

Next bounded work: compare array-format colour-store and texture/readback descriptor contracts, using this central helper difference as a candidate. A simple channel permutation alone cannot explain arbitrary near-255 bytes or zero probe results; preserve the complete round trip.

## Candidate and first physical result

Built isolated GCC14 Mesa candidate `mesa-array-color-20261113-001`, changing only COLOR_8_8 and COLOR_8_8_8_8 BE swap decisions to NONE. Native branch-contract checks preserve every other format and all LE behavior. Full library build and offline cube/RGB/native-constant shader compilation plus loader checks pass (qualification-003). qualification-002 failed due to omitted test fixture, corrected before qualification-003. This is a candidate until target acceptance, not a blanket change to all GPU objects.

Runtime staged independently as `/opt/tabor-array-color-20261113`, all 29 payload hashes checked, USB root restored RO, kernel016 unchanged. Identical physical clear fixture changes from failed scrambled colours to Piglit pass for all three RGBA probes. Captured CB_COLOR0_INFO changes 0x1002802a -> 0x10028028, ENDIAN_8IN32 -> NONE. No GPU faults/controller timeouts. Six captured compute submissions match canonical/published bytes. Evidence: ../clear-array-color-001/. This validates the clear/readback round trip; cube rendering is a separate pending gate.

Subsequent identical draw-based RGB fixture still fails all three probes with (0,0,0,0), exit1, no GPU faults, compute publication gate pass: ../rgb-array-color-001/. Clear-only path is physically verified; vertex/uniform/shader-driven draw remains unresolved. Did not launch another visible cube because the draw gate still fails. Prepared visible harness is unexecuted. The unchanged previous runtime remains on disk.
