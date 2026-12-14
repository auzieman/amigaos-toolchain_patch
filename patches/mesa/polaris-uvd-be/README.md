# Polaris UVD and VCE firmware byte order

Mesa 25.0.7 candidate for the RX 550 on big-endian powerpcspe. Apply the two
patches in numeric order after the existing RadeonSI and kernel port changes.

| Boundary | Finding |
| --- | --- |
| UVD create, decode and destroy messages | Mesa fills a mapped firmware buffer with native fields. Patch 0001 serializes the header and each active payload immediately before unmap. The codec review covers AVC, AVC PERF, HEVC, VC-1, MPEG-2, MPEG-4 and the common MJPEG fields. |
| UVD decode feedback header | Mesa initializes its size as a native word. Patch 0001 writes it in little-endian order. The decoder does not read any other `dec->fb` words in this source. |
| UVD ENC and VCE feedback | Mesa reads firmware-written status and byte counts as native words. Patch 0002 converts the fields at the reads. VCE converts both offsets before subtracting. |
| Compressed bitstream, scaling matrices and byte fields | The payloads are byte sequences and keep their existing layout. Signed multibyte fields preserve their bit patterns during conversion. |
| Command rings, indirect buffers, addresses and fences | The [kernel interface audit](../../../docs/builds/interface-closure-20261108/README.md) records the decoder's ring and indirect-buffer hardware swap, the encoder's little-endian primary ring, and the remaining encoder IB and VCE consumer qualification. These patches change the separate firmware data buffers. |

## Verification

Both patches applied to the Mesa 25.0.7 files listed below. CPU probes were
compiled with warnings as errors on x86 and with GCC 14 on the A1222. The
decoder test filled every scalar and byte-array element in the active message,
including signed counts, 16-bit arrays, MVC fields and initialized feedback.
Nine messages and feedback headers totalled 32,040 bytes. Patched A1222 and
unpatched x86 output matched byte for byte, as did patched and unpatched x86
output. Unpatched A1222 output differed in 5,374 bytes. The matching payload
SHA-256 was `7f42787a0748d54a4def90cd9a6774c2511f6b4ce35a870f0c29abb50fd70e71`.
The patched UVD ENC and VCE status and byte-count expressions also passed
CPU probes on both architectures.

A full Mesa package build, installation and RX 550 playback test remain
pending. No probe submitted work to the GPU.

| Input | SHA-256 |
| --- | --- |
| `src/gallium/drivers/radeonsi/radeon_uvd.c` | `4f514e1976f7ec8d13d697aa4652350193e263cd4951c1ebfa353d357466c96c` |
| `src/amd/common/ac_uvd_dec.h` | `a09c609106500a2921b992667ccaafe7da7fc13f0dc8d2dd6abd080a838278c3` |
| `src/gallium/drivers/radeonsi/radeon_uvd_enc.c` | `43fe6c2d7b1115444b56bf842bb9eb4c04b59e24f2e4dd800ccd777256b3cc39` |
| `src/gallium/drivers/radeonsi/radeon_uvd_enc.h` | `7f2ad043cbb189788e426f2bd8b638ed6ac402caa260b5fc4ebff19d5651f3eb` |
| `src/gallium/drivers/radeonsi/radeon_vce.c` | `e45d61b1d0c160be120c2f9e11255d1aed5cf4f2c6865e7a6f35dda4df221ab1` |
