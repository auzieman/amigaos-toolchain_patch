# CPU-rendered framebuffer cube — 2026-11-08

bench/fb-cube.c is a freestanding PPC32 integer-only wireframe renderer. It
queries the current32bpp truecolor framebuffer, validates geometry/channel
bounds, backs up its320x320 rectangle before writing, rotates/project eight
vertices and draws12edges using fixed-point arithmetic. It submits no GPU
commands or modeset, and uses no GL API. This is a console/scanout demo, not
accelerated3D or Cube2.

On R730, QEMU/e500v2 executes64frames against a regular-file framebuffer model.
First-frame byte readback passes and the full8MiB-sized file is restored exactly.
The identical hash-verified binary executed240frames on physical candidate007;
first-frame readback passed, the rectangle was restored and SSH survived with
kernel taint0. See fixture-receipt.json and physical-result.txt. User visual
confirmation of the animation is separate from CPU/readback evidence.

Normal completion restores pixels; interrupted execution retains an exclusive
raw backup on /run but is not claimed to restore automatically. Runtime files
remain in tmpfs and the USB root is unchanged.
