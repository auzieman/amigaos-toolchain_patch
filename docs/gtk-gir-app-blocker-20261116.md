# GTK application build blocker (16 November 2026)

The full desktop dependency audit at `work/full-desktop-audit-20261116-001` marks GTK3 and Geany broken through `dh-sequence-gir`. This is a bootstrap closure issue, not an unattempted GObject Introspection source.

* `work/port-cross-blockers-20261115-004-base-libraries-gobject-introspection/receipt.json` built `gobject-introspection_1.84.0-1_powerpcspe.deb` and `gobject-introspection-bin_1.84.0-1_powerpcspe.deb` with the `nogir` build profile. The former's control metadata requires `binutils-powerpc-linux-gnuspe:any` and `gcc-powerpc-linux-gnuspe`, neither available as a Debian package in the audit pool. The cross SDK contains the executables, but is delivered as `tabor-spe-toolchain_14.2.0+spe6_amd64.deb`; this does not satisfy those package names.
* The apparent missing `gobject-introspection-bin-linux` is a virtual package provided by `gobject-introspection-bin` according to Debian's source `debian/control`; it is not a separate binary to build.
* `work/port-gcc14-boot-media-20261113-003-desktop-services-glib2.0/receipt.json` built GLib 2.84.4 with `nogir`, so it did not produce `gir1.2-glib-2.0-dev`. The non-`nogir` GLib build needs the GIR tools, forming the expected bootstrap cycle.

Next: package the native powerpcspe GNU binutils/GCC provider or adjust GObject Introspection's cross-build dependency metadata to reference a real pinned provider while retaining target runtime requirements. Then rebuild GLib without `nogir`, audit the resulting `gir1.2-glib-2.0-dev`, and run a normal GObject Introspection/GTK3/Geany sbuild sequence. Do not add a fake empty binutils package: it would make the dependency audit pass without delivering the tools.

Application scope: classic `e-uae` last appeared in Debian squeeze/wheezy (`0.8.29-WIP4-10`, contrib), so it needs a historical-source port. Trixie has `fs-uae` 3.1.66-2, but it requires SDL2, OpenAL, GLEW, MPEG2, and GLib development packages before a normal sbuild. Firefox ESR needs GTK3 plus Rust/LLVM/Clang, so it is a later application lane.
