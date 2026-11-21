import importlib.util, os, subprocess, tempfile, unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location('mgc', Path(__file__).parents[1] / 'scripts/meson_gi_cross.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

GENERATED = "[binaries]\nc = 'powerpc-linux-gnuspe-gcc'\n\n[properties]\nc_args = ['-O2']\n"
GI = "# header\n[binaries]\ng-ir-compiler = '/usr/bin/powerpc-linux-gnuspe-g-ir-compiler'\ng-ir-scanner = '/usr/bin/powerpc-linux-gnuspe-g-ir-scanner'\n"


class WrapperTests(unittest.TestCase):
    def run_wrapper(self, with_gi):
        d = Path(tempfile.mkdtemp())
        real = d / 'debcrossgen.distrib'
        real.write_text('#!/bin/sh\nfor a in "$@"; do case "$a" in -o?*) printf %s "$GENERATED" > "${a#-o}";; esac; done\n')
        real.chmod(0o755)
        gi = d / 'cross' / 'powerpc-linux-gnuspe-gobject-introspection.ini'
        if with_gi:
            gi.parent.mkdir(); gi.write_text(GI)
        wrapper = d / 'debcrossgen'
        wrapper.write_text(m.WRAPPER.replace('/usr/share/meson/', str(d) + '/'))
        wrapper.chmod(0o755)
        out = d / 'cross-file.conf'
        env = dict(os.environ, GENERATED=GENERATED, DEB_HOST_GNU_TYPE='powerpc-linux-gnuspe')
        subprocess.run([str(wrapper), '-o' + str(out)], check=True, env=env)
        subprocess.run([str(wrapper), '-o' + str(out)], check=True, env=env)  # idempotent
        return out.read_text()

    def test_gi_tools_join_binaries(self):
        text = self.run_wrapper(True)
        binaries = text.split('[properties]')[0]
        self.assertIn("g-ir-scanner = '/usr/bin/powerpc-linux-gnuspe-g-ir-scanner'", binaries)
        self.assertEqual(sum(l.startswith('g-ir-scanner') for l in text.splitlines()), 1)
        self.assertIn("c_args = ['-O2']", text)
        self.assertNotIn('# header', text)

    def test_without_gi_unchanged(self):
        self.assertEqual(self.run_wrapper(False), GENERATED)

    def test_command_escapes_percent(self):
        self.assertNotIn('%s', m.chroot_setup_command().replace('%%', ''))
        self.assertIn('dpkg-divert --local --rename', m.chroot_setup_command())


if __name__ == '__main__':
    unittest.main()
