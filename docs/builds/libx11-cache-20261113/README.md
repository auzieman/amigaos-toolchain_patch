# LibX11 cross-configure correction

Factory run001 failed LibX11 2:1.8.12-1 during XORG_CHECK_MALLOC_ZERO:
`cannot run test program while cross compiling`. Compilation had not started.
The shared defaults already carry a hash-pinned, target-measured
`xorg_cv_malloc0_returns_null=yes` answer. The factory's explicit
`configure_cache_sources` list omitted libx11, so the worker removed that cache
from its generated specification.

The workstation plan now includes libx11 in that list. The focused retry profile
uses the same correction and normal Debian source, dependencies and GCC14 SPE5
root; no upstream library code or package feature is changed.

The existing allocation predicate was recompiled with GCC14 SPE5 and the restored
SPE glibc, then executed with the qualified e500v2 user emulator. It reports
`malloc_null=0 realloc_null=1 calloc_null=0`, confirming the existing `yes` answer.
See probe-receipt.json and guest.log. This is a configure-answer regression;
it is separate from installed X11 and physical desktop acceptance.

Full-package retry: `port-libx11-cache-retry-20261113-001` on the build server.
The full normal Debian package build passed and its payload inspection completed.
It produced libx11-6, libx11-dev, libx11-xcb1 and libx11-xcb-dev for powerpcspe.
The recorded build time is88seconds (141seconds including package setup).
See build-result.json for package hashes, cache value and inspection hash.
Receipt SHA256:68ea815e80cdf2053d86e96b4f6b10c65ace205613c6af5cda0f0a50bd77d123.
Installed desktop acceptance remains separate.
