# PPC register capture qualification

A1222 returned on kernel6.12.113-tabor-modular, PCI1002:67ff, unbound/no framebuffer.
Candidate d93b819572c3fd7a5c2ffb2c03891effb7c05247f6060ac66a939593b62ba581
is combined explicit-LE upload + startup diagnostics, installed module tree unchanged.

Attempts001/002 exposed missing rescue-root dd/rmdir; script adjusted to avoid them.
Broad capture004 overruns1349289 events, so beginning lost. Its raw trace retained on
R730 hardware-evidence/ppc-smu-20261106/registers.trace SHA256
92522a8c33f6d4120f4a11a4d1b88182c892fc765c332142e297d2d5da875d5f.
Attempt005 with larger buffers still overran; stopped tracing to limit perturbation.
Neither is an accepted complete startup trace. These demonstrate polling volume and
instrumentation overhead, not the hardware root cause.

Attempt006 filters only data/control/mailbox writes, selected reset/clock/upload index
writes and nonzero mailbox responses. Zero trace loss,19 events. No upload; warm
state reused, then commands252/253/250/251/254 sent with no captured nonzero response.
Device probe fails-22, no framebuffer or driver binding, SSH works. User observes HDMI
signal drop during tests. This does not establish functional display initialization.
Index filtering limits interpretation of other data writes; not a complete read trace.
Saved narrow-* files reflect this actual limited trial. dmesg ring wrapped around cleanup,
so next script revision captures continuous /dev/kmsg from before module operations.

Cold power-on and USB boot required for next narrow capture. Prepared command:
sh /root/trace-ppc-smu-first-bind.sh /root/smu-diag-le-hardware-20261106-001/amdgpu-candidate.ko d93b819572c3fd7a5c2ffb2c03891effb7c05247f6060ac66a939593b62ba581 /root/ppc-smu-first-bind-20261106-007
No boot defaults or firmware environment saved. No reset requested remotely.
