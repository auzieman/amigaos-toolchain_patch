# A1222 playback handoff

## Verified state on 2026-12-12

- **Guile 3.0:** Commit `d1b00ab` fixes the cross-endian relocation order and
  patches the native Guile assembler used by sbuild. The fixed build is in
  `/srv/build/cross-guile-20261211/out-fix` on the R730. Its package and
  buildinfo hashes match the changes file, and the runtime, libs and dev
  packages match their copies in the ladder repository. Claude verified QEMU
  and physical bootstrapping. The extracted board copy at `/var/tmp/gt`
  returned 42 in a fresh smoke test, with a locale warning.
- **Kernel and audio:** The board is running e2e-028, which carries early L2
  SRAM-to-cache setup (0049) and advertises the measured fixed 60 kHz frame
  clock (0048). The board's PulseAudio default and alternate rates are both
  60000 Hz. Real-clip pitch and sustained A/V sync still need confirmation.
- **Graphics and browser:** Mesa be18 and the enabled GStreamer VA plugin
  are present. Claude observed YouTube playback after the update. Loaded VA
  libraries alone do not identify the active decoder or establish sustained
  hardware decode. Record the stream codec, selected decoder and dropped
  frames on the next playback run. The live Midori launcher already contains
  the experimental JSC heap settings, with a rollback copy at
  `/usr/local/bin/midori.pre-jsc-gc`. The running Midori and WebKit processes
  started before the launcher edit and did not inherit those settings. A fresh
  launch and a matched workload are needed to compare responsiveness and peak
  memory.
- **Memory copy:** Claude's standalone prefetch prototype passed 8,393,484
  checks and measured 375 MB/s versus 194 MB/s for libc in that run. The
  glibc integration and its string tests are pending. GPU readback is a
  separate path; the outstanding graphics work is DMA-BUF import in Emotion
  and validation with real playback.

## Dependency and performance follow-up

- Pango 1.56.3-1 requests man pages when it selects `pango1.0-tools`.
  Keep `python3-docutils` available with `nodoc`, which still suppresses
  independent HTML documentation. The frozen APT indexes resolved Docutils
  and its dependencies in the ladder root. The architecture-dependent build
  succeeded and indexed `pango1.0-tools_1.56.3-1+taborn1_powerpcspe.deb`
  along with its matching libraries. The refreshed planner marked AppStream
  and FontForge ready. Doxygen is still building on the shared app chain.
- GCC14 sbuild candidate `2.41-12+deb13u4+taborcopy1` is retained on the R730
  in `/srv/build/glibc-e500-copy.hcEhQL`. Its patch enables in-range prefetch
  for the aligned forward word-copy path on e500. Both memcpy and forward
  memmove use that path. The generic tail, misaligned source and backward
  memmove paths stay on the existing code. The board guard-page probe passed
  45,185 cases against both the installed baseline and the extracted
  candidate libc. Across three runs, median aligned 3 MiB memcpy went from
  211 to 345 MiB/s and forward memmove from 277 to 518 MiB/s. The first
  candidate slowed small cached copies in the same test. The revised
  `taborcopy2` build at `/srv/build/glibc-e500-copy2.3Ng1yq` uses the
  original path below 8 KiB. Its seven reported binary artifacts passed
  their checksums. The extracted libc passed 46,537 guard-page and overlap
  cases. Across four interleaved runs, median aligned 3 MiB memcpy went
  from 208 to 386 MiB/s and forward memmove from 274 to 645 MiB/s. The
  sampled smaller copies showed no regression. The upstream glibc suite
  has not run, and the board still uses its original system libc.
- The installed JavaScriptCore package is `2.52.6-1+tabor10`, the SPE
  Baseline JIT candidate. The installed WebKit package is
  `2.52.6-1+tabor3`. An isolated JavaScriptCore allocation-and-traversal
  probe gave median warm times of 759 ms with JIT disabled, 653 ms with JIT
  enabled and stock GC, and 588 ms with JIT enabled and the launcher GC
  values. These are medians of three fresh processes for each configuration,
  with eight warm evaluations per process. Peak RSS was 44–47 MiB in all
  configurations. In the separate private Midori/Xvfb timing fixture, the
  stock GC runs reached their second animation frame at 945 and 968 ms.
  The launcher GC runs took 977 and 1099 ms. The browser fixture showed
  no GC benefit, so YouTube responsiveness remains unverified.
- Emotion's GStreamer sink maps the decoded frame on the CPU in
  `emotion_alloc.c` and hands CPU image data to Evas in `emotion_sink.c`.
  The retained EFL 1.28.1 source implements direct EGL DMA-BUF import in
  `gl_drm`. The current board uses `gl_x11`, so the end-to-end fast path
  needs a compatible X11/EGL native-image importer as well as DMA-BUF caps
  and lifetime handling in the sink. Preserve the existing CPU path for
  software-decoded frames and failed imports.
  The board passed a synthetic GBM XR24 import through X11 EGL 1.5 with
  implicit modifier negotiation, and X11 EGL advertises NV12 import. The
  installed VA driver allocated an NV12
  surface but returned VA status 0x24 for both composed and separate PRIME2
  exports. In the retained Mesa source, the big-endian NV12 chroma alias
  resolves to G8R8, which has no entry in the VA plane export map. The
  composed descriptor uses NV12 as its single DRM format and needs only
  the planes' handles, offsets and strides. The `be18+prime1` candidate
  removes the per-plane format gate for that mode and keeps the separate
  mode's format checks. The R730 build under
  `/srv/build/mesa-be18-prime.VxaGgT` produced the same 20 binary package
  identities as be18 and passed all reported package hashes. With the four
  needed packages extracted to a scratch directory, the board exported a
  synthetic VA NV12 surface with one DMA-BUF object and two planes and
  imported it through X11 EGL. The probe does not submit compressed video,
  verify pixel colors, or exercise Emotion and Midori playback.

## Approved hardware decode trial

The board ran both isolated candidates from their extracted package trees.
FFmpeg produced 12 matching NV12 frame hashes with the system libc and
`taborcopy2` in software decode. Mesa `be18+prime1` decoded the same 12
720p H.264 frames through VAAPI and matched every software frame hash after
download. On `Tabor-Linux-a1222.mov`, the combined candidates decoded 120
1080p H.264 frames and converted the AAC track to 60 kHz PCM in a four-second
decode-to-null run. FFmpeg reported no decode errors. The desktop service
stayed active and the compared kernel logs showed no new GPU reset or
timeout messages. Board logs are in `/var/tmp/tabor-playback-trial.Q8N4X5`.
Screen presentation, audible output and sustained A/V sync remain separate.

## Midori and R730 package follow-up

After Midori was closed, the transient board user service
`tabor-midori-prime-trial` opened `Tabor-Linux-a1222.mov` with the extracted
Mesa candidate. Its WebKit process mapped the candidate Gallium library and
the GStreamer VA plugin, and a PulseAudio sink input appeared. Verification
of the active decoder and visible playback quality remains separate.

The AppStream and FontForge GCC14 cross attempts reached APT dependency
resolution, where the cross chroot could not co-install the target inputs.
The expanded-repository logs are under `/srv/build/appstream-cross-repos.Rldlnz`
and `/srv/build/fontforge-cross-repos.s7OVo8`. Both sources remain ready in
the existing emulated native ladder. The pinned TPM2-TSS and GnuPG sources
are staged under `/srv/build/ladder/roots/root-1/src/gpg-producers.JRdSim`.
The package chain waits on Doxygen, which is already compiling there.

## YouTube follow-up

The user confirmed visibly improved YouTube playback in Midori with some
frames still dropped. Page load and interaction latency remain open.
Retain the same browser profile and URL for a future comparison. Measure
navigation and first paint separately from dropped frames, and record the
selected stream codec and resolution. The isolated page test did not show
a GC tuning benefit, so the larger heap settings need their own comparison
before attributing any browser speedup to them.

The app gap is AppStream for GIMP, FontForge for LibreOffice, and an
installable GPG provider for both. Poppler, GEGL, curl, SANE, CMIS and GPGME
are indexed. APT traces their shared failure to the GPG provider required by
`libgpgme11t64`. AppStream and FontForge are ready for native emulated builds
on the R730. Their cross attempts stopped at dependency installation.
Doxygen was compiling at 93% while all five existing ladder roots were busy.

## Rage and OpenArena regression triage

The board still has Mesa be18 installed. The approved PRIME trial used
private be18+prime1 libraries. In an isolated Rage launch using those
libraries, the GStreamer trace created `vah264dec`, `videoconvert` and
Emotion's sink. The current sink maps frames for CPU access before handing
image data to Evas. The same 60 1080p H.264 frames from the Tabor movie
took 0.226 s with VA surfaces retained on the GPU, 3.471 s when the
decoded frames were downloaded to system memory, and 4.804 s with
software decode. Logs are in `/var/tmp/tabor-rage-trace.qQFNpX`.
The transfer alone exceeds the two-second frame budget. End-to-end
Rage rendering remains separate from this measurement.

OpenArena's saved profile already selects `opengl1`. The running
Enlightenment session did not inherit `GALLIUM_THREAD=0` from
`/etc/environment`. Short offline OpenArena runs on the installed
RadeonSI driver completed and captured frames both with and without
the setting. The reported distortion did not recur in those captures.
The existing user-local desktop launcher now passes the established
`GALLIUM_THREAD=0` workaround explicitly. Its previous copy is
`openarena.desktop.pre-gallium-thread`. In-game captures are under
`/var/tmp/tabor-openarena-gl.Ko16Va`.

## OpenArena timedemo and fullscreen distortion

The same 600-frame bundled demo measured 17.4 FPS at 800×600 fullscreen
with threaded rendering disabled, 17.5 FPS at 1680×1050 fullscreen with
threading disabled and 14.5 FPS at 1680×1050 fullscreen with threading
enabled. The user saw distortion during the last run, at 800×600 with
threading disabled. This leaves the fullscreen distortion open even
with the packaged launcher default. The brief earlier windowed probe
did not reproduce it. The board's Xorg TTM buffer-release warning
predated the timedemo and the compared kernel logs had no new GPU reset
or timeout. Per-run logs are under `/var/tmp/tabor-arena-fps.PJun5e`.

The matched 800×600 windowed replay reached 17.9 FPS and the user
confirmed it looked clean. The corresponding 800×600 fullscreen
replay reached 17.4 FPS with visible distortion. The RX 550 is PCI
1002:67ff on a 2.5 GT/s ×4 link. Xorg uses RadeonSI glamor and exposes
DRI3 and Present. A forced-DRI2 fullscreen control fell back to software
`softpipe`; it was stopped and excluded from the hardware comparison.
Fullscreen presentation versus windowed composition is the narrowed
boundary. A hardware-only comparison of the presentation paths remains
open. The board's active Xorg configuration was unchanged.

## Historical baseline on 2026-12-11

2026-12-11. Goal is accurate playback of the user's real `.mov` in Rage on
the physical A1222, with normal pitch, smooth video and stable A/V sync. The
user's real clip played poorly after the audio rebind. Its exact path and
codecs still need confirmation. The small synthetic fixtures below only
establish individual parts of the pipeline.

## Board state

- SSH from the workstation to `tabor-r730-build`, then to `a1222`. Board host
  name is `tabor-pny`. Desktop user is `tabor`, display is `:0.0`, and the
  normal desktop service is `tabor-e-session.service`.
- Kernel was `6.12.113-tabor-e2e-026`. The AMD Radeon RX 550 (Polaris11) has
  direct, accelerated RadeonSI OpenGL. Mesa VA/DRI installed version was
  `25.0.7-2+deb13u1+spe5+bocap1+idx1+def1+be17`.
- Rage `0.4.0-0tabor1` and media-enabled `libemotion1 1.28.1-1+taborn1` are
  installed. That Emotion update added the missing GStreamer playback module.
- The GStreamer VA plugin is still named
  `/usr/lib/powerpc-linux-gnuspe/gstreamer-1.0/libgstva.so.disabled-be-uvd`.
  `vah264dec` is unavailable and Rage uses software video decode.
- Audio card 0 is `sndsoctabor`. PulseAudio rediscovered its 48 kHz sink after
  an audio-only rebind. Xorg survived the window-manager restart used to
  release the mixer handle.

## Video decode

The installed Emotion layer decoded changing frames from synthetic H.264 MP4
and VP8 WebM clips, and Rage reached GStreamer `PLAYING` on both. In a
decode-only benchmark, five seconds of 720p H.264 took 7.9 seconds, and the
480p clip took 4.2 seconds. Rage completed the silent synthetic 480p clip,
which does not establish desktop rendering quality, audible pitch, or real
clip sync.

A direct FFmpeg VA-API test against `/dev/dri/renderD128` initialized the
RadeonSI driver, delivered one frame, then timed out the kernel's UVD ring
at 20:15:41 UTC. The GPU reset lost VRAM and ended Xorg. Restarting
`tabor-e-session.service` restored accelerated rendering. Keep the hardware
path off for the current desktop. Follow the existing user-present board
bring-up procedure before a physical hardware-decode trial.

Two **source-only** fixes are staged in this checkout for Mesa 25.0.7:

1. [UVD firmware message serialization](patches/mesa/polaris-uvd-be/0001-radeonsi-serialize-uvd-firmware-messages.patch)
   converts multibyte fields at the create, decode and destroy publication
   boundary and writes the feedback buffer size in little-endian order.
   Compressed bytes and scaling tables retain their byte order.
2. [UVD ENC and VCE feedback reads](patches/mesa/polaris-uvd-be/0002-radeonsi-read-encoder-feedback-little-endian.patch)
   convert the firmware-written status and byte counts before using them.

[Patch receipt and source hashes](patches/mesa/polaris-uvd-be/README.md).
The patched PowerPC output matched the working x86 reference for all 32,040
bytes of nine CPU-only message and feedback fixtures. The unpatched PowerPC
output differed in 5,374 bytes. Encoder feedback probes passed on both
architectures. The existing kernel audit separately covers its byte-order
policies and lists encoder indirect buffers and VCE command fetch as open
boundaries. Carry the existing big-endian stack forward and trace each
producer and consumer against x86. The package build, installation and
hardware playback are still pending. These patches are untracked on branch
`factory/recondition-20261120` under `tabor-spe-toolchain`. Preserve them if
using a clean Mesa worktree or a build machine.

## Audio clock

Direct ALSA through `hw:0,0`, using a silent S16_BE stereo stream with a
nominal 48,000 Hz rate, measured **59,999.6 frames/sec** against a monotonic
timer. The drain estimate used accepted frames minus `snd_pcm_delay`. The
same rate was measured before and after the complete audio-only rebind.
The 25% speedup explains the high pitch. Separate AAC decoding reproduced a
660 Hz reference tone exactly.

The first machine-driver-only rebind waited for Enlightenment's open
`controlC0` handle. The compositor's D-Bus `Core.Restart` on its actual
session bus freed that handle without restarting Xorg. That partial rebind
restored the card but its PCM pointer then stalled. A coordinated rebind
of the machine, SSI, audio DMA children and WM8776 restored active playback.
PulseAudio's socket and service were stopped during that reset and restored.
Avoid repeating the partial rebind or treating a listed card as proof that
PCM is advancing.

The kernel logs `Tabor WM8776 MCLK fixup: overriding 12288000 Hz -> 24576000 Hz`.
WM8776 master control read as `0x00c2`, consistent with DAC master and
512:1. A physical MCLK of 30.72 MHz would explain 60 kHz at that divider,
but the oscillator itself has not been measured. Verify the exact downstream
kernel's override, clock source, SSI clock routing and physical LRCLK/MCLK.
A fixed 30.72 MHz master would require 640:1 for 48 kHz, outside the
driver's ratio table. ALSA exposed no user clock/divider control. Direct
44.1 kHz and 38.4 kHz requests both failed ratio configuration.

Board scratch files are under `/tmp/tabor-audio-clock.OADWC7/`. The
`alsa-clock.py` probe measures the direct hardware clock. Use it with
`pasuspender` only when no stream is active. The reference and compensated
metronome WAVs are there for an audible comparison. The compensation fixture
is a diagnostic, not a configured system preset. Source context lives in
[the audio packaging directory](packaging/tabor-audio/README.md).

## Finish and verify

- Confirm the exact movie and record codec, dimensions, frame rate, audio
  rate and duration with `ffprobe`. Keep the input untouched.
- Build the pinned Mesa candidate through the existing R730 package lane.
  Qualify the command, firmware-message and feedback byte boundaries before
  trying the complete decode path on the physical card.
- Correct or select a measured board-specific audio clock configuration.
  Verify the PCM frame rate against monotonic time and an audible reference.
- Verify the real movie on the physical desktop, including decoded and
  dropped frames, visible smoothness, pitch, and A/V sync over time.
- EFM hover preview is a separate bug. Ethumb wrote valid MP4 and WebM
  thumbnails, then segfaulted in `libeo`, including with the rebuilt Ethumb
  and Emotion packages staged together. The image thumbnail test passed.
