# Fresh-power SMU TOC serialization hardware trial

2026-11-06 A1222 fresh USB boot, kernel6.12.113-tabor-modular, uptime44s before
trial. Candidate5d01f7587925f8ba20ce915c71e33333e919fd23e29e8e934ec3de5a510011cf,
staged byte-verified shared TOC wire-encoder plus explicit LE upload/diagnostics.
Module installed only in memory; disk module/boot defaults preserved.

Protected SMU startup succeeds again: response1, status3 (DONE+PASS), same selected
Polaris11 firmware. Earlier secondary SMU load firmware failed error no longer
occurs. Initialization reaches gfx_v8_0 hardware initialization and fails ring gfx
self-test -110 (scratch register completion not observed). Final driver probe -110;
no framebuffer or bound display driver, SSH healthy. This is progress at the targeted
transfer-table boundary, not full graphics acceptance or proof all firmware paths work.

PCIe error registers captured after ring failure/cleanup:
ERR_DR00100000 CAP_STAT00000005 R0=10000020 R1=ff210001
R2=ff000000 R3=00c06100. Must decode against P1022 PCIe definitions and establish
when error arose before treating it as cause rather than cleanup side effect.

Next code review: gfx_v8_0_ring_test_ring emits three native-word ring entries;
ring_write stores native words, but gfx_v8_0_cp_gfx_resume explicitly enables
CP_RB0_CNTL.BUF_SWAP for BE. Therefore do NOT simply add cpu_to_le32 in generic
ring_write: could double swap or affect other rings. IB emission also requests
BE swapping. Review effective packet bytes, hardware swap support, ring base/read/
write pointer state and PCIe transaction error evidence together. PCI/DMA mappings
and writeback accessibility remain relevant at this later execution stage.
