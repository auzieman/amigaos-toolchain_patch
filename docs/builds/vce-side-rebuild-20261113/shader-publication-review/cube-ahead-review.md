# Cube path beyond upload

Fixture uses24 interleaved vertices: position, normal, color, each3float32; stride36bytes,total864bytes. Six triangle-strip draw-arrays calls begin0,4,8,12,16,20 with count4. No index buffer is involved, so index endian conversion is not exercised here.

Decoded the actual canonical captured PM4, rather than just the fixture: all six draw starts/counts agree. Inline position descriptor words03200000/00240001/00000360/0006f3ac reconstruct VA0x103200000, stride36, extent864. Upper address bits are retained; interpreting word0 alone would incorrectly report truncation. Highest position read ends at840, normal at852, color at864, all within the interleaved allocation. Details in cube-draw-bounds.json. These are intended packet values, not descriptor-memory readback.

Spilled normal/color descriptor writers converge on the existing LE32 serialization loop after both regular and draw_vertex_state branches. Native float vertex data is handled by ac_nir_native_vertex_scalar in the opencoded fetch path. Actual captured VS includes the byte-rearrangement instructions for fetched float words. Constant uploader separately uses util_memcpy_cpu_to_le32; descriptor words are not the same object as the floating-point payload and must not be swapped a second time.

Looked ahead at color setup: si_initialize_color_surface -> ac_init_cb_surface -> register emission through the same published command stream. Captured CB_COLOR0_BASE0x0102801c in256-byte units reconstructs0x102801c00 within COLOR_BUFFER mapping0x102800000..0x1029fffff. This retains high address bits as well. No justified extra swap at this register writer was found.

Important acceptance limit: this fixture has draws but no pixel probes. PIGLIT pass or exit0 is not pixel correctness; current Mesa can exit0 after detecting the VM fault. Keep kernel fault/reset gate. A visible kmscube test additionally includes KMS mode selection/GBM scanout, which this off-screen fixture does not exercise. Do not confuse the earlier mode switch with successful shader execution.

No hardware run, GPU algorithm change, timeout extension, or new byte conversion was applied in this review. The instrumented shader-destination comparison remains the prepared next discriminating test.
