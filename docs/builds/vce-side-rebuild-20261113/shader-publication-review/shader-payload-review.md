# Shader payload candidate

Parent: mesa-native-constants-20261113-001 (BE OpenGL native constant decode + existing shader readback/report corrections).
Candidate: R730 work/mesa-shader-payload-20261113-001. Added fix-aco-end-marker-publication.patch. GCC14 build exit0, isolated2CPU/6GiB. Offline qualifier1CPU/2GiB passed cube/RGB compiler and loader checks plus dynamic constant-array compiler fixture. No hardware execution.

## Concrete uncovered store

ACO emit_program sets exec_size before appending five native0xbf9f0000 instruction-shaped UMR end markers. upload_binary_raw converted only exec_size bytes, then memcpy-copied the tail containing markers and constant data. Full VS/compute marker words consequently reached publication in BE order; epilog markers already lay inside its exec_size and were correctly LE. The two different stores were not equivalent on PPC32.

The patch identifies full-shader ownership and the same fragment-epilog condition used by ACO's append_endpgm policy, asserts the expected five marker values, and explicitly serializes those five words after the tail copy. Constant data is not blanket-swapped. No binary-cache structure/layout change, no change to native stored binaries, and no second conversion of part markers.

## Exact byte comparison

Cube compute upload52bytes: only offsets32..51 changed. Cube VS upload880bytes: only offsets860..879 changed. All five tail words now decode LE as0xbf9f0000. Fragment upload84bytes is unchanged and already has correct LE markers. Constant-array fragment is byte-identical to the independently corrected native-constant candidate, retaining its native constant bytes and decode code. Machine-readable details in payload-byte-result.json.

These markers are appended for UMR disassembly and follow normal s_endpgm. Their wrong storage is established; contribution to the observed VM fault is not established. Do not claim correcting them proves the full cube timeout resolved.

## Physical candidate

stage-shader-payload.py installs a separate runtime under /opt/tabor-shader-payload-20261113, retains previous candidates, verifies every regular-file hash and restores USB root RO. run-shader-payload.py selects that exact runtime, requires a fresh boot, and enables final shader-buffer readback before draw. It requires at least three successful shader readback reports and no GPU fault/reset to pass. Physical shader/mode/pixel acceptance remains separate. No readback/render is permitted on the known failed boot03cb8618-f9b8-4ab4-9036-586e832a6763.
