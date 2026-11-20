# Installed-base dynamic-loading failure

The GCC14 development root boots Bash, but its normal mmdebstrap installation
stops configuring libc/PAM/Debconf. Basic Perl works; loading FileHandle or
Debconf::ConfModule crashes with status139 under both user-mode and full-system
ppce500/e500v2 QEMU. The system probe uses the actual new root and a separate
bounded guest; the user's interactive console is left running.

The full-system fault is libc dlsym+0x84, text offset0x9a204: it loads through
an uninitialized stack slot at SP+48 and dereferences the resulting null pointer.
The source uses RETURN_ADDRESS(0). A reduced two-line protected PIC function
compiled with the qualified GCC14 SPE5 reproduces the bad frame lookup:
`lwz r9,16(r1); lwz r31,4(r9)`, with no preceding initialization of SP+16.

Patch0021 carries the depth-zero backchain correction into the active GCC14
powerpcspe backend. FRAME_GROWS_DOWNWARD under stack protection makes FRAME
name locals, so depth zero must use stack_pointer_rtx. The historical GCC8
candidate contained the same correction in its active backend; this is a
GCC14 forward port, not a compiler downgrade. No hardening flag is disabled.

An isolated compiler clone/rebuild is running on the build server under
4CPUs/6GiB. The accepted SDK and signed archive remain unchanged. Required
checks: old/new reproducer comparison, runtime return-address fixture, existing
ABI gates, regenerated libc/dlopen/Perl checks, and normal root configuration.
No completed installation or netinstall acceptance is claimed yet.

Focused regression passed: old SDK5 exits on SIGSEGV; candidate prints
RETURN_ADDRESS_OK and exits0. Existing nine C ABI checks, four C++ checks
and permutation runtime checks also pass. The first permutation invocation
incorrectly linked CRT startup into a freestanding fixture; the corrected
-nostdlib invocation and both logs are retained. Candidate SDK6 packaging is
in progress; libc and installed-root acceptance are still pending.

SDK6 and isolated clean root009 were created successfully. A protected PIC
freestanding caller compiled through the installed SDK inside the normal
sbuild user namespace, with the SDK read-only, runs successfully. The normal
Debian libc build is now using that qualified isolated root and a new
crossbuild-essential metapackage pinning SDK6. The first preparation attempt
caught a stale source-patch hash from the prior frozen spec; the retry uses
the reviewed current patch and regenerates Debian control normally. No hash
check or package-state guard was disabled.

The rescue root also lacked proc/sys/dev mounts; tools/qemu/rescue-init.c fixes
that launch setup. A separate boot verified mounts and two visible e500v2 CPUs
before replacing/reconnecting the interactive rescue guest. `ps` remains an
uninstalled procps payload; lsmem's memory-block interface and POSIX mqueues
remain kernel-configuration limitations. This is still not full base acceptance.

Normal Debian sbuild libc compilation completed successfully in645seconds.
Diagnostic extraction of its actual libc6/libc-bin packages into an isolated
copy of the prior root now passes basic Perl, FileHandle and Debconf module
loading (all exit0), where the old libc crashed. Signed archive008 and a fresh
normal mmdebstrap install are running; retain stage1-init limitations until
full init outputs and normal boot acceptance complete.
