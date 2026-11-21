"""sbuild chroot-setup command: let every cross meson build find gobject-introspection's tools.

debhelper's meson build system writes its cross file with /usr/share/meson/debcrossgen
(from the package's own compiler flags) and passes only that one file. Meson then
cannot find g-ir-scanner/g-ir-compiler, which gobject-introspection:HOST provides as
QEMU-backed <triplet>-g-ir-* wrappers and lists in
/usr/share/meson/cross/<triplet>-gobject-introspection.ini. Packages that pass that
file themselves (graphene) build GIR; the rest fail at the first .gir (harfbuzz,
at-spi2-core) or need a per-package patch.

The command runs before build dependencies are installed and diverts debcrossgen
with dpkg-divert, so meson's own script is installed as debcrossgen.distrib and a
wrapper takes its place. The wrapper runs the real script, then copies the
[binaries] entries of the gobject-introspection cross file into the generated one
when that file is installed. Builds without gobject-introspection are unchanged.
"""
import shlex

DEBCROSSGEN = '/usr/share/meson/debcrossgen'

WRAPPER = r'''#!/bin/sh
# Tabor: meson's debcrossgen plus gobject-introspection's cross tools (see meson_gi_cross.py).
set -e
/usr/share/meson/debcrossgen.distrib "$@"
out=
for arg in "$@"; do case "$arg" in -o?*) out=${arg#-o} ;; esac; done
host=${DEB_HOST_GNU_TYPE:-$(dpkg-architecture -qDEB_HOST_GNU_TYPE)}
gi=/usr/share/meson/cross/$host-gobject-introspection.ini
if [ -n "$out" ] && [ -f "$gi" ] && ! grep -q '^g-ir-scanner' "$out"; then
  tools=$(mktemp)
  sed -n '/^\[binaries\]/,/^\[/{/^[a-z]/p}' "$gi" > "$tools"
  sed -i "/^\[binaries\]/r $tools" "$out"
  rm -f "$tools"
fi
'''


def chroot_setup_command():
    """One shell command for sbuild --chroot-setup-commands (percent-escaped)."""
    commands = [
        'set -eu',
        'mkdir -p /usr/share/meson',
        shlex.join(['dpkg-divert', '--local', '--rename', '--divert', DEBCROSSGEN + '.distrib',
                    '--add', DEBCROSSGEN]),
        'printf %s ' + shlex.quote(WRAPPER) + ' > ' + DEBCROSSGEN,
        'chmod 0755 ' + DEBCROSSGEN,
    ]
    # sbuild expands percent escapes before invoking the shell.
    return '; '.join(commands).replace('%', '%%')
