# Physical x86 Radeon control

User transplanted the A1222 card into ASUS x86 tower. Test USB boots UEFI;
SSH public-key login works via USB Ethernet at192.168.1.253. Root UUID matches
f5dc3323-93d0-49bc-a3ea-ffeddb62bbd9. USB retains stale hostname r630-openstack-01;
that is not evidence of R630 hardware. Stock Debian kernel6.12.94+deb13-amd64.

Exact PCI match:1002:67ff revisionff, subsystem1002:0b04. AMDGPU binds successfully,
Display Core DCE11.2 initializes, UVD/VCE initialize, amdgpudrmfb exists and
DRM exposes card0/renderD128 with DP/DVI/HDMI connectors. No SMU startup failure
in captured boot log. This validates stock x86 driver initialization for this card;
it does not independently expose SMU handshake/readback values, or prove3D rendering.
Firmware file hashes captured; selected polaris11_k_smc.bin matches the A1222 file.
Different kernel/config and cold boot versus PPC warm trials remain control differences.
Next engineering comparison needs matched diagnostic startup/readback instrumentation,
not an inference that protected-mode reads must work because the x86 driver initializes.
Logs captured by capture-amdgpu-reference and fetched over key-only SSH.

## Register-level follow-up

Working state read through existing synchronized SMC debugfs interface: status3
(DONE+PASS), flags1, sampled PC0x20564. First firmware word0x35771e80 and first
16 words readable. Whole SRAM comparison differs29520/32493;28350 words return
aaaa5555. This invalidates using that pattern alone as proof of failed upload.
State is after initialization, not reset-asserted, so not a matched readback trial.

Controlled PCI unbind/rebind with unchanged stock driver recovers framebuffer.
Isolated ftrace records256862 selected register events, zero drops/overruns.
No index write to0x20000 occurs: this warm trial does not execute firmware upload;
already-running SMU is reused. Raw26MB trace retained on tower at
/var/log/a1222-x86-reference/rebind-trace-001/registers.trace, SHA256
44f0eb8b099438565b1fb0c21397e5155357a8e9c1a8d8bedb421b6a06a40c23.
Summary/stats retained here. Source condition smu7_is_smc_ram_running explains
why this warm x86 success does not exercise the PPC failure path. Whether platform
firmware starts SMU before the first Linux bind remains unproven.

Prepared alternate initramfs and GRUB entry Debian x86 - SMU reference (hold AMDGPU),
with modprobe.blacklist=amdgpu and no explicit AMDGPU module in alternate initramfs.
Normal working entry/initramfs unchanged; syntax and archive contents verified.
Script scripts/trace-amdgpu-first-bind.py holds PCI matching while loading module,
then enables isolated register trace and performs first bind. Requires cold held boot;
not executed yet. User requested to power-cycle/select alternate entry. SSH/Ethernet
should remain available; no graphics acceleration until the test binds the driver.

## Held-driver first-bind trial completed

User reports new boot with held entry; cmdline verified modprobe.blacklist=amdgpu,
module absent before test. Physical power-off duration not independently measured.
Scoped PCI override prevented binding while module/tracepoints loaded; trace enabled
before first Linux bind. Bound successfully, framebuffer restored, SSH healthy.
190962 captured events, zero overruns/drops. Unlike warm rebind, this trial DOES upload
SMU firmware. All32493 DATA_11 upload values equal explicit-LE firmware model, zero
mismatches. Upload duration6.682ms under tracing. This validates modeled register
values against real x86 execution, not PCI wire contents on PPC.

Startup trace: reset asserted1; auto-increment enabled0x800 then disabled0;
status cleared; reset released. IRQ event changes e0084->f0084. Before Test,
response register is1. Argument0x20000, Test0x100, response cleared0 then becomes1
approximately53.131ms later; status3 means DONE+PASS. Flags subsequently become1.
Reset control readback after upload40000001 includes bit30 RegReset (per source
mask); retain without assuming that bit alone explains PPC failure.

Earlier PPC diagnostics show response/status0 and no startup completion. Thus
register-level handshake/precondition divergence is measured; which PPC write or
hardware condition causes it remains unproven. Startup SRAM read restrictions remain
unqualified; working-state poison reads cannot stand in for matched reset-stage reads.

Full first-bind trace retained on tower:
/var/log/a1222-x86-reference/first-bind-trace-001/registers.trace,
SHA2562bbfff70d4419797e22b0e121d0672f2dd237aa410202687e6c639b16a65a3ac.
Summary, upload comparison and outcome saved alongside this document. Normal boot
entry remains default; current held boot now has AMDGPU successfully bound.

## Evidence preservation before next PPC capture

Full first-bind trace copied to R730 hardware-evidence/x86-smu-20261106/first-bind-registers.trace;
SHA256 matches original2bbfff70d4419797e22b0e121d0672f2dd237aa410202687e6c639b16a65a3ac.
Captured working-platform-state.json: first256 PCI config bytes, command0x407,
BAR resources,40bit DMA masks, link8GT/s x8, PM active, SMC register snapshots,
firmware and PM reports, VBIOS hash only. No VBIOS image imported into repository.
A1222 SSH unreachable while card remains in x86; paired PPC capture not executed.
Prepared shell trace now includes pre/post-bind PCI config snapshots; failed-probe
cleanup can disable PCI again, so post-failure config is not pre-start evidence.
