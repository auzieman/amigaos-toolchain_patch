# Fresh-power PPC SMU trace: startup succeeds, secondary firmware load fails

User reports power cycle and USB boot; observed kernel6.12.113-tabor-modular,
uptime112.5s before trial. GPU1002:67ff initially unbound, no framebuffer.
Candidate d93b819572c3fd7a5c2ffb2c03891effb7c05247f6060ac66a939593b62ba581:
explicit LE upload + startup diagnostics; no SRAM readback loop. Module installed
only in memory, root module tree/boot files unchanged. PCI matching held until trace
ready; no forced reset or authentication bypass outside normal driver sequence.

32809 narrowly selected events; zero overruns/dropped events. First32493 upload
words serialize to SHA256977f3b19c7028db29c95348539f751bd93d5bcb1dd8c20dd4cc58e848de0a998,
identical to full x86 upload/reference firmware. Continuous kmsg retained.

Pre-start response1, protected1/security1. After upload IRQ-ready response1.
Test command100 argument20000 at115.363297s; successful response/status observed
by115.416458s, about53ms later, consistent with x86. SMU status3 (DONE+PASS).
This trial no longer fails protected SMU startup. Prior warm negative trials are
not erased: reliability across power/reset conditions remains unqualified.

Next failure at120.658559s: SMU load firmware failed in smu7_request_smu_load_fw,
after address commands252/253/250/251 and firmware mask command254. Native transfer
TOC fields/layout in the current big-endian source differ from the historical
working startup/firmware-load patch. Review/port that precise later-stage change;
not proof yet that it fully explains the timeout. Video-memory visibility and GPU
address values also require comparison. Device probe-22, no framebuffer, SSH healthy.

No claim of graphics fix or complete Debian parity. Next action is a separate
transfer-table serialization candidate with exact layout/byte comparison before
constrained build; no further warm retries of unchanged inputs.
