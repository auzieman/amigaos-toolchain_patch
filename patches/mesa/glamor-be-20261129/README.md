# Glamor on Polaris11 big-endian: compute-ring fault and blank fills

Two patches for the Mesa 25.0.7 tree the desktop uses. Mesa MIT licence; this does not relicense anything.

**Base.** Debian mesa 25.0.7-2+deb13u1 with `debian/patches/series`, then, in this order:

- the candidate chain 0001-0012 and 0014 from `docs/builds/`: radeonsi-aco 0001/0002, mesa-le-ib 0003-0005, systemic 0006, 3d-contracts 0007-0009, command-compare 0010, buffer-boundaries 0011, native-vertex 0012, f2f-fix 0014;
- `patches/mesa/polaris-be-20261113` 0001-0006;
- the four `patches/mesa/*-20261117` patches.

All 23 apply with `git apply` and no fuzz. Every per-file hash in the `*-source.json` evidence files matches the reconstructed tree at the matching point in the chain (`docs/builds/glamor-polaris-20261129/scripts/apply-auz-mesa.sh`, `check-auz-src.py`).

Apply these two with `patch -p1` from the source root, 0001 then 0002.

## 0001: LE IB publication follows the kernel parameter

`src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp`.

With `amdgpu polaris11_le_user_ib=1`, the kernel fetches GFX and compute user IBs little-endian. Mesa writes them little-endian only when `TABOR_POLARIS11_LE_IB=1` is set; the default is off. `boot/start-a1222-x.sh` starts Xorg without the variable, so glamor's IBs are fetched byte-reversed.

On the A1222 (kernel 020), that faults on the first glamor draw:

    GPU fault detected: 147 0x00084401
     for process Xorg pid 529 thread Xorg:cs0 pid 532
     VM_CONTEXT1_PROTECTION_FAULT_ADDR   0x0FF00401
     VM fault (0x01, vmid 1, pasid 9) at page 267387905, read from 'TC1' (0x54433100) (68)
    ring comp_1.0.1 timeout, signaled seq=32, emitted seq=34
    GPU reset begin! ... BACO reset ... VRAM is lost due to GPU reset!

The patch makes the variable's default the value of `/sys/module/amdgpu/parameters/polaris11_le_user_ib` (read once, cached). The variable still overrides it either way. Mesa and the kernel then agree without any environment.

## 0002: threaded context converts user constant buffers on big-endian

`src/gallium/auxiliary/util/u_threaded_context.c`.

radeonsi converts a user constant buffer to the GPU's little-endian order when it uploads it (`si_upload_const_buffer`, `util_memcpy_cpu_to_le32`). Patch polaris-be 0006 routes the state tracker's uniforms through that path.

The threaded context (`u_threaded_context`) intercepts a user constant buffer, uploads it itself with `u_upload_data` (a plain copy), and hands radeonsi a real buffer. radeonsi's conversion never runs, so uniforms reach shaders byte-reversed: `1.0f` (`3f800000`) reads as `0000803f`, a denormal that flushes to zero. Every glamor solid fill takes its colour from a uniform, so every fill comes out black.

This is also why rendering needed `AMD_DEBUG=vs,ps`: any shader-stage debug flag makes radeonsi skip the threaded context (`si_pipe.c`: "When shaders are logged to stderr, asynchronous compilation is disabled too"). `GALLIUM_THREAD=0` gives the same results as `AMD_DEBUG=vs,ps`; `radeonsi_sync_compile`, `MESA_SHADER_CACHE_DISABLE` and `AMD_DEBUG=nodmashaders` do not.

The patch makes `tc_set_constant_buffer` on a big-endian host allocate with `u_upload_alloc` and copy with `util_memcpy_cpu_to_le32`, the same conversion radeonsi applies to a user buffer it uploads itself. Little-endian hosts are unchanged.

## Still needed at run time: TABOR_NATIVE_VERTEX_DATA=1

Float vertex attributes still need the native-vertex path from candidate 0012, which is off by default (`TABOR_NATIVE_VERTEX_DATA=1`). Without it, glamor's float-vertex draws land off target. These patches do not change 0012's default, since its own README calls it diagnostic.

## Results

Offscreen test `x8-fill`: 64x64 RGBA8 FBO, desktop GL context like glamor's. Five cases (clear, constant colour, uniform colour, GL_SHORT positions, and glamor_rects' instanced GL_SHORT/GL_UNSIGNED_SHORT layout), each drawn in red, green and blue. Kernel 020, power-cycled boot, no faults in any case:

| Mesa | Variables | Bad |
|---|---|---|
| 26.2.3 big-endian tree (control) | none | 0 of 15 |
| 25.0.7 above, with 0001 | none | 12 of 15 (clears only) |
| with 0001 | `TABOR_NATIVE_VERTEX_DATA=1` | 12 of 15 |
| with 0001 | `AMD_DEBUG=vs,ps` | 9 of 15 |
| with 0001 | `TABOR_NATIVE_VERTEX_DATA=1 AMD_DEBUG=vs,ps` | 0 of 15 |
| with 0001 | `TABOR_NATIVE_VERTEX_DATA=1 GALLIUM_THREAD=0` | 0 of 15 |
| with 0001 + 0002 | none | 9 of 15 |
| with 0001 + 0002 | `TABOR_NATIVE_VERTEX_DATA=1` | **0 of 15** |

Where the GL_SHORT case passes without native vertex data, that is a coincidence: the byte-reversed coordinates of that one quad still cover the sampled centre pixel.

Xorg 21.1.16 with modesetting and `AccelMethod glamor`, 25.0.7 with 0001 + 0002, `TABOR_NATIVE_VERTEX_DATA=1` only:

- glamor initialises;
- the core drawing probe (fills and PutImage, window and pixmap, depth 24 and 32) passes 24 of 24;
- Enlightenment, Terminology and elementary_test render correctly;
- no fault, timeout or reset; taint 0.

Without the patches, the same probe fails 18 of 24 with `TABOR_POLARIS11_LE_IB=1`, and faults without it.

Without a rebuild, the same result needs `TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1 GALLIUM_THREAD=0` in Xorg's environment.

Logs, scripts and the test source: `docs/builds/glamor-polaris-20261129/`.

## Also noticed, not addressed

This 25.0.7 build reports GL 3.2 compatibility with GLSL 1.50, has no ES3-renderable EGL config (every config's `EGL_RENDERABLE_TYPE` is `0xd`), and refuses an `EGL_NO_CONFIG_KHR` context (`EGL_BAD_MATCH`). Glamor does not need any of these.
