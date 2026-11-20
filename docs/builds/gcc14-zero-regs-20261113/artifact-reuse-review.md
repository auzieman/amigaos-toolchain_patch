# Reuse review for successful GCC14 package outputs

The prior reuse predicate required equality with the current SDK receipt.
Selecting SPE4/SPE5 therefore discarded otherwise matching successful SPE3/SPE4
build receipts from pipeline reuse. Debian normally retains successful packages
across a compiler bug-fix update; rebuilding failed consumers does not require
rebuilding the entire archive after each compile-only correction.

The explicit policy admits only these already qualified compiler identities:

| SDK | Receipt SHA256 | Evidence |
| --- | --- | --- |
|14.2.0+spe3|95081b3e65158005bac6c76875857dd994d2812f359fcf864ef9dc4a6a0a842a|Installed apt-sysroot qualification and full LibXt/libcap2/slang2 sbuild passes in ../gcc14-sdk-20261113/ |
|14.2.0+spe4|2b43453f772fe7713cf7a956ec02a1e7f8089e5d4c448cd01a4b3a6ca233b6a3|Permutation regression/ABI qualification; full Berkeley DB and systemd bootstrap passes |

Source review:0019 forces memory-backed permutation operands into registers
before constructing the same existing SPE instructions; the demonstrated old
failure is an unrecognizable-instruction ICE, not an ABI change.0020 supplies
full-width GPR clearing for the optional zero-call-used-regs pass; the old
OpenSSL path ICEs before producing an accepted package. It does not change the
calling convention or target runtime layout. Hardened9C/4C++ and64permutation
runtime cases pass with the candidate. Existing target runtime packages remain
unchanged. No wrong-code or ABI invalidation requiring an archive-wide rebuild
was established by either fix.

This is an explicit successful-artifact review, not permission to compile new
packages using old SDKs. New requests select SPE5 and its qualified root.
run-port-build still requires a successful package status, matching source
version, architecture, supported profiles, binary revision and source patch,
plus the hash-pinned payload inspection. Subsequent audits verify retained
archive artifacts before using them. Failed receipts never become successes.
GCC8, SPE1/SPE2, unknown compiler hashes and unreviewed/ABI-changing updates remain
excluded. A demonstrated wrong-code issue must revoke affected identities or
record explicit package rebuild requests before reuse.

Focused tests cover current/reviewed identities, unknown/GCC8 rejection,
unaccepted review, ABI changes and an unqualified current foundation.
This change is staged for subsequent immutable submissions; existing workers
retain their original code and policy.
