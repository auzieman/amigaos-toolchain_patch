# Combined GCC14 runtime physical trial

Fresh kernel015 boot 03cb8618-f9b8-4ab4-9036-586e832a6763. Protected first bind004 completed. Combined runtime hashes qualified before launch.

Off-screen standard Piglit cube shader fixture failed the kernel fault gate despite application exit0. TC0 read fault at page0x2c00 (byte address0x02c00000), VMID5/PASID2, protection status0x0a048002. Gfx timeout signaled1/emitted2; automatic reset succeeded. SSH remained available to retrieve evidence.

The patched Mesa fault parser now produces a detailed VM fault report, retained as vm-fault-report.txt. Kernel VM trace recorded274 events with zero overruns/dropped events. Recorded low mapping immediately preceding fault spans pages0x2a00..0x2bff; fault page0x2c00 lies immediately beyond it. This is a lead, not proof of the responsible descriptor or access. Inspect report resource bounds, shader accesses and emitted addresses against mapping/update events before changing encoding or allocation policy.

No visible cube acceptance. No additional render after reset. Trace, kmsg, shader uploads and canonical/published IB retained alongside result.json.
