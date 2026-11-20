# Combined SMU upload byte-order and diagnostics trial

Physical A1222, kernel 6.12.113-tabor-modular, Polaris11 1002:67ff.
Candidate SHA256 d93b819572c3fd7a5c2ffb2c03891effb7c05247f6060ac66a939593b62ba581.
R730 constrained build completed; .config and Module.symvers match the accepted modular baseline.
Ordered experimental changes: startup diagnostics plus explicit little-endian firmware-word decoding.

Warm module replacement completed. Firmware lookup succeeds for polaris11_k_smc.bin,
version 0x1800, payload 129972 bytes, start 0x20000. SMU status and response remain zero;
sampled PC moves 0x80 -> 0x2724 -> 0x80 -> 0x88. Startup fails, device probe returns -22,
and no framebuffer appears. Samples do not establish every instruction executed between reads.
SSH remains usable. Installed module tree remains unchanged; the experimental module is
only loaded in memory. This is a negative warm-state trial, not a cold-power-cycle result.

Historical patch review must distinguish pre-start upload/handshake paths from transfer
and AVFS work reached later. Do not skip authentication or treat successful insmod as
successful device initialization.
