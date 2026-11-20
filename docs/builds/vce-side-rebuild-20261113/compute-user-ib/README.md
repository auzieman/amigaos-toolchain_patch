# Matched userspace compute IB contract (016)

## VCE analogy, concrete source path

Derfs ac85909 made ring and separate VCE messages share software LE storage with hardware swap disabled. Kernel015 init self-tests pass under that contract. The source review found a directly relevant unextended userspace path:

1. si_pipe.c creates aux_context.shader_upload and compute_resource_init as PIPE_CONTEXT_COMPUTE_ONLY.
2. si_create_context sets has_graphics=false; ws->cs_create selects AMD_IP_COMPUTE.
3. Mesa tabor_explicit_le_gfx_ib selected only AMD_IP_GFX, leaving auxiliary COMPUTE IBs native BE.
4. Kernel amdgpu_cs_pass2 selected is_le=true only for GFX. gfx_v8_0_ring_emit_ib_compute therefore requested legacy swap2 for native userspace compute, unlike the explicit-LE compute self-tests.

Native storage + swap2 is an intended older contract, not proof of a source-level missing swap by itself. However it leaves the actual shader-upload queue outside the software-LE route already demonstrated by the working self-tests. The paired patch deliberately moves this queue onto that known-tested contract. Whether the legacy hardware path caused the observed shader fault requires hardware acceptance; do not label the hypothesis proven.

## Implementation

0035-compute-user-ib-software-le.patch extends the existing opt-in kernel LE selection to GFX/COMPUTE on BE Polaris11 and updates its parameter description. mesa-compute-user-ib-software-le.patch extends the same family/option predicate to both IPs. Existing preamble, final publication and chained-fetch logic share that predicate, so final buffers are serialized once and fetch swap is0. No shader-data blanket swap or CPU-native ioctl conversion.

Diagnostic capture now includes auxiliary compute IBs and labels submission IDs by IP. run-compute-le.py requires kernel016, at least one compute capture with canonical/published bytes equal, >=3 successful shader destination readbacks, application pass and no GPU fault/reset. It refuses known failed boot IDs. Do not use this Mesa option with kernel015: it would serialize compute bytes while015 still requests native fetch swap2.

## Builds / validation

R730 kernel work/e2e-usb-20261113-016: complete kernel,43modules, matching firmware bundle; config changes only release suffix. Firmware hashes unchanged from015. Module SHA256 d015ad5edeae84f67239969d65cc743250a06cd9185ea76ab3c35cde6db5c74e. Kernel build pinned existing GCC14 tools image,2CPUs/4GiB.

Mesa work/mesa-compute-le-20261113-001: GCC14 build passed,2CPUs/6GiB. Includes preceding native-constant and marker corrections plus destination readback/report changes. Offline cube/RGB/constant-array compiler/loader qualification passed. The no-op profile is Polaris12, so these compiler gates alone do not exercise the Polaris11 opt-in. Separately compiled exact new predicates and serializer under GCC14/SPE and executed16family/IP/option cases under e500v2 QEMU; actual BE stored-byte checks passed. Details in contract-result.json. No hardware queue/fetch execution in those checks.

## Board preparation

Complete016 kernel/modules staged and readback-verified inactive before selection. Runtime /opt/tabor-compute-le-20261113 staged separately; all29regular-file hashes verified; USB root restoredRO. Select016 only after both are ready; retain015 rollback and original014 rollback. No remote reboot/render submitted. First-bind016 harness verifies installed module hash and normal modprobe retains polaris11_le_user_ib=1. Actual016 boot, console and accelerated rendering acceptance pending.


## Kernel016 physical mode cycle

Matched compute-LE runtime completed 599 frames per mode at approximately 60 fps in 640x480, 1280x720 and 1920x1080. Keeping SSH stdin open removed the earlier EOF/user-interrupted exit. No GPU fault/reset was detected during the cycle and SSH remained responsive. The user observed black/purple output rather than a cube; visible rendering acceptance fails. Earlier RGB probes likewise returned zero while fences completed. Evidence: `../cube-016-modes-002/`. Do not treat frame counts as pixel correctness. The opt-in shader destination readback previously blocked in a CPU futex and remains disabled.
