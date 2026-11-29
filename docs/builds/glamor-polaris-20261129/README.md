# Glamor on the A1222: evidence for patches/mesa/glamor-be-20261129

Kernel 6.12.113-tabor-e2e-020, amdgpu loaded with `polaris11_le_user_ib=1`, each run on a power-cycled boot. Everything runs from an `/e8` tmpfs chroot: the session stage, plus Xorg 21.1.16 (modesetting + glamor) with libepoxy 1.5.10 (GLX on) and libpciaccess 0.17. Nothing is installed on the board's root.

The patch README has the causes and the result tables.

## Scripts

| Script | Where | What |
|---|---|---|
| `apply-auz-mesa.sh` | replica | Debian 25.0.7 source plus the 23-patch chain, no fuzz; stops at the first patch that does not apply |
| `check-auz-src.py` | replica | per-file hashes from the `*-source.json` evidence against every commit of the reconstructed tree |
| `build-mesa25-auz.sh` | replica | builds that tree with GLX (`-Dplatforms=x11 -Dglx=dri`), adding libXxf86vm 1.1.4 and libelf 0.192 to the stage |
| `mk-auz-le-default.sh`, `mk-auz-tc-const.sh` | replica | apply patch 0001, then 0002, and build each |
| `e8x-stage.sh` | Windows side | stages `/e8` on the board (`A1222=user@host` selects the board) |
| `e8x-mesa-swap.sh` | board | selects which Mesa `/opt/a1222-gl-spe3/lib` holds |
| `e8x-glamor.sh` | board | Xorg + glamor, the core drawing probe, then E, Terminology and elementary_test; checks the kernel log after each step |
| `e8x-auz-matrix.sh` | board | the Xorg matrix: unpatched with and without variables, patch 0001 alone; captures `/dev/kmsg` raw, because the PWR_TRACE lines overflow the ring buffer |
| `e8x-fill-matrix.sh` | board | `x8-fill` per Mesa and variable |
| `x8-fill.c` | test | offscreen GL draw-feature isolation (see the patch README) |

## Results

- `xorg-matrix.txt`, `xorg-matrix-fault-kmsg.txt`: the Xorg matrix. The fault (compute ring, TC1 read, BACO reset) occurs only for the unpatched Mesa with no variables.
- `fill-matrix.txt`, `fill-debug-flags.txt`, `fill-gallium-thread.txt`: `x8-fill`, narrowing the problem from `AMD_DEBUG=vs,ps` to the threaded context.
- `fill-both-fixes.txt`: `x8-fill` with 0001 + 0002.
- `xorg-glamor-both-fixes.txt`, `desktop-both-fixes.png`: Xorg + glamor with both patches and `TABOR_NATIVE_VERTEX_DATA=1`: 24 of 24, desktop correct.
- `xorg-glamor-linux-be-26.2.3.txt`: the 26.2.3 control under the same Xorg, 24 of 24.

## Side finding

On this toolchain, `backtrace()` called from a signal handler segfaults in libgcc's `ppc_backchain_fallback`. That is why Xorg's crash handler died instead of printing a backtrace while this was being set up. Not addressed here.
