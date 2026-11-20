# Read-only GPU check after6.12 rollback

Physical A1222:6.12.113-tabor-modular, CPUs0-1 previously confirmed, kernel
taint0 and no modules loaded. PCI1002:67ff at0001:01:00.0 (Polaris11/Baffin)
is enumerated with VRAM/MMIO resources assigned; enable=0, no bound driver,
no DRM/fb device. Runtime power status active is not GPU initialization proof.
Old bridge BAR0 allocation warning persists; GPU BARs exist. This warning alone
is not established as the SMU/initialization failure cause.

Installed amdgpu.ko SHA256:
6c51a545081a6bb1b0f55641f1a3f14fbe6e7991362d4b3eb192b05b17c4404e.
Matches docs/builds/full-amd-firmware-20261105/module-dependency-hashes.txt
(original baseline module), not the later4f80e4c7... stage-gated experiment.
Prior stage-gated source reached8MAP_QUEUES plus KIQ self-tests and GPU MQD
readbacks, then suffered a PCIe storm/SSH loss. Do not repeat that failed bind
unchanged, or mistake installed baseline for a current backport.

No module load/reset, MMIO reads, PCI config writes, ROM enabling, firmware
change or bind attempted. Collected sysfs/proc metadata and kernel log only.
Next source action: compare post-resource ring-test and later init boundaries
against pinned newer AMD source, select justified6.12-compatible changes with
markers and artifact provenance; protect USB root/off-board logging before any
one-shot hardware test. New7.3 kernel is not the main Trixie path.
