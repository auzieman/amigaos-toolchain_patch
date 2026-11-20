# SystemTap SDT bootstrap

`0001-sdt-bootstrap-profile.patch` applies to Debian systemtap 5.1-5.
The `pkg.systemtap.sdt` profile selects only systemtap-sdt-dev, retains the
normal full-source recipe outside that profile, and omits tracing-suite-only
build dependencies during bootstrap. A full source rebuild remains required.

The recipe generates dtrace from its Python template and sdt-config.h from
an actual cross-compiler assembler capability check matching upstream configure.
It compiles a STAP_PROBE1 consumer before packaging. The profile uses the Debian
host GNU tuple for CC and declares its native Python generator explicitly.

Earlier bootstrap attempts omitted generated files. Their receipts remain
failure evidence; package production alone did not qualify those headers.
The corrected recipe is undergoing the normal sbuild/Python bootstrap queue;
no successful integration or installed-system acceptance is claimed here.
