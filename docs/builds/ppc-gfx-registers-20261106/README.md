# Live graphics-ring register capture without rebuilding

A1222 remained SSH reachable, kernel6.12.113-tabor-modular. AMDGPU debugfs interface
absent after failed probe, PCI device still enumerated/runtime active. Used existing
register tracepoints during controlled rebind of unchanged TOC candidate
5d01f7587925f8ba20ce915c71e33333e919fd23e29e8e934ec3de5a510011cf.
No raw /dev/mem, new module build, arbitrary mailbox command or boot-file change.

108007 register events, zero drops/overruns. Ring setup writes:
CP_RB0_CNTL=0043880a (also8043880a while pointer-write enabled),
CP_RB0_WPTR=0, read-pointer address high/low=ff/00401000,
ring base=ff006090, base_hi=0 (register stores GPU address shifted8).
Scratch initial writecafedead;100000 scratch readscafedead; neverdeadbeef.
CP_STAT initially0 then80c00000 during7997 observed reads.
Graphics ring test still-110; no framebuffer/binding, SSH healthy.

Evidence demonstrates live host register access and programmed ring setup, not GPU
fetch success. No CP_RB0_RPTR read was emitted by existing code in this trace; no
inference of its value. Doorbell write isn't covered by these MMIO tracepoints.
Actual ring packet bytes and GPU-consumed pointer are not captured yet. Next
instrumentation must snapshot those plus PCIe fault before cleanup. Decode ring
address through GART/page tables and inspect effective endian/swap handling;
no basis yet for another blanket conversion or claiming a missing tty mode.

Raw registers.trace and trace statistics retained with summary.json and continuous
kmsg. Limited physical snapshot, not full graphics or workstation acceptance.
