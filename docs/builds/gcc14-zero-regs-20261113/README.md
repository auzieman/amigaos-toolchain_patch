# GCC14 SPE register-clearing crash — 2026-11-13

OpenSSL3.5.7 failed with GCC14 SPE4 during `zero_call_used_regs`, preserving
Debian's `-fzero-call-used-regs=used-gpr`. A two-line function calling an external
function and adding one to its result reproduces the same change_address_1 /
emit_move_insn / default_zero_call_used_regs stack. A tail-call-only fixture
did not trigger it. No OpenSSL feature or hardening flag is disabled.

Candidate0020 supplies the SPE target's register-clearing hook: requested GPRs
are cleared using the existing full-width V2SI evxor instruction instead of
materializing a vector zero constant from memory after register allocation.
Non-SPE targets and remaining register classes retain the default hook.
The candidate must compile the reproducer, preserve return values and clear
both halves of the requested physical SPE GPRs. Focused runtime and ABI gates,
SDK/root packaging and the full OpenSSL retry remain necessary.

Build method: retain the accepted source/SDK unchanged, clone the existing
compiler object tree into a new server work directory, overlay only the
candidate source, and rebuild under four CPUs/6GiB with network disabled.
Rollback is simply retaining the prior SDK; no live package/root is replaced.
Evidence directory: `work/gcc14-zero-regs-20261113-001` on the build server.


Focused qualification passed: the old compiler ICE is reproduced, candidate
compilation succeeds, a freestanding runtime fixture verifies all64bits of
nine requested GPRs are zero and return42 survives. All nine C ABI checks,
four C++ checks and64 permutation cases pass on the corrected e500v2 QEMU with
`-fzero-call-used-regs=used-gpr` enabled. SDK14.2.0+spe5 is packaged; a new
apt-managed clean root is being provisioned. No default compiler policy or
running package root has changed yet. OpenSSL full package retry is pending.

Harness corrections are retained on the server: the ABI fixtures require
`--cli` rather than their PID1 pause mode, and the freestanding permutation
fixture requires `-nostdlib` rather than a C runtime startup object. These were
invocation errors, not weakened target checks.


SDK5 clean root007 now passes its installed compile/runtime check through the
normal sbuild UID/GID mapping, network-disabled namespace and read-only SDK
mount. Cross-build-essential1.0+spe12 pins that SDK. Compiler policy/defaults
select this qualified foundation for new submissions; existing immutable runs
remain unchanged. Full OpenSSL/Berkeley DB retries are submitted as
`port-gcc14-zero-regs-consumers-20261113-001`; broader submission remains held
until their results are reviewed. No application installation is claimed.

The first installed probe put its bind source below a private host ancestor
unavailable to the mapped namespace. The accepted retry uses the existing
sbuild temporary area with mapped ownership; parent access policy was not
relaxed. Failed logs remain evidence and are not acceptance.


## Factory integration corrections

The first normal consumer submission exposed stale native SDK/adapter pins;
no consumer compilation occurred. Root008 aligns the foundation lock with SPE5.
Submission preflight now compares policy receipt/path, native SDK digest and
filename, foundation version, Debian adapter changelog and adapter SDK Depends.
Tests reject stale digest, package version and adapter version before dispatch.
The native input digest field is `receipt_sha256`; it is not a generic `sha256`.

Shared-root creation also used ismount() despite the existing exact-mount
helper. Reusing a same-filesystem bind stacked duplicate SDK mounts and the
package preflight correctly refused them. The root builder now uses the same
locked ensure_read_only/require_read_only path as package workers. Controlled
normal unmounts and foundation restoration left exactly one read-only mount;
two repeated ensures leave that count unchanged. Initial cleanup errors remain
retained. No package payload/cache was deleted or active worker unmounted.

Active full OpenSSL retry: `port-gcc14-zero-regs-consumers-20261113-004`.
The preceding metadata/mount failures are retained, not treated as package
success. Berkeley DB is reused from its reviewed successful SPE4 build.
See [artifact reuse review](artifact-reuse-review.md) for the explicit accepted
GCC14 identities; GCC8 and unknown compilers are excluded.


## Normal package acceptance and wider restart

Full OpenSSL3.5.7 sbuild passed with SDK5, all Debian hardening retained,
producing six inspected binary packages. Receipt SHA256:
`b199924a479902d028bd20f66c00b72a64ee31e813086f09ed80421de3ad495d`.
The qualification pipeline completed cleanly and reused the reviewed full
Berkeley DB build. Compiler consumer qualification is now passed. Full systemd
is still an actual dependency-closure/image requirement; unrelated qualified
builds no longer wait for that entire chain as a compiler proof.

Factory `port-gcc14-workstation-factory-20261113-001` is running the217-source
plan with SDK5/root008 and the explicit successful-artifact reuse policy.
Foundation preflight passes. Geany/GIMP/LibreOffice and the real corosync/dlm/
sanlock producers needed by LVM are source-pinned/cached and selected. Browser
and Zed target support remain separate reviews. This is not an installed base
or desktop. The retained glibc source-configuration hold requires a reviewed
patched standard-build spec; it does not stop independent ready sources.
