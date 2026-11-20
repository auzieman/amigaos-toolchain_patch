"""Exercise the hook after sbuild's outer percent expansion, then real sh/dpkg."""
import hashlib
import importlib.util
import re
import shutil
import subprocess
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'gate', Path(__file__).parents[1] / 'scripts/build_input_gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


@unittest.skipUnless(shutil.which('dpkg-query'), 'Requires a Debian build host')
class InputGateTests(unittest.TestCase):
    def setUp(self):
        self.version = subprocess.check_output(
            ['dpkg-query', '-W', '-f=${Version}', 'coreutils'], text=True)
        self.path = '/usr/bin/sha256sum'
        self.digest = hashlib.sha256(Path(self.path).read_bytes()).hexdigest()

    def execute(self, version=None, digest=None):
        hook = gate.starting_build_hook([{
            'package': 'coreutils',
            'version': self.version if version is None else version,
            'files': {self.path: self.digest if digest is None else digest},
        }])
        # Same single-pass substitution as Sbuild::Build; importantly, shell
        # quoting does not protect %s from this outer expansion.
        expanded = re.sub(r'%(SBUILD_SHELL|%|s)', lambda m: {
            '%': '%', 's': 'bash -i </dev/tty >/dev/tty 2>/dev/tty',
            'SBUILD_SHELL': 'bash -i </dev/tty >/dev/tty 2>/dev/tty',
        }[m[1]], hook)
        return subprocess.run(['sh', '-c', expanded], capture_output=True, text=True)

    def test_matching_installed_input_passes(self):
        result = self.execute()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('TABOR_BUILD_INPUTS_VERIFIED', result.stdout)

    def test_wrong_version_stops_before_success_marker(self):
        result = self.execute(version='0-invalid')
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('TABOR_BUILD_INPUTS_VERIFIED', result.stdout)

    def test_wrong_digest_stops_before_success_marker(self):
        result = self.execute(digest='0' * 64)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('TABOR_BUILD_INPUTS_VERIFIED', result.stdout)

    def test_file_name_percent_is_also_escaped(self):
        hook = gate.starting_build_hook([{
            'package': 'coreutils', 'version': self.version,
            'files': {'/usr/share/%SBUILD_SHELL': self.digest},
        }])
        self.assertIn('/usr/share/%%SBUILD_SHELL', hook)


if __name__ == '__main__':
    unittest.main()
