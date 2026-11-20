import sys
from collections import UserDict
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from binary_package_completeness import package_set

class BinarySetTests(unittest.TestCase):
    declared = 'libexample deb libs optional arch=any\nlibexample-dev deb libdevel optional arch=any\nexample-data deb misc optional arch=all\nexample-x86 deb misc optional arch=amd64\n'
    def inspect(self, produced):
        return package_set(self.declared, produced, 'powerpcspe', lambda host, pattern: pattern in ('any', host))
    def test_runtime_alone_does_not_complete_source(self):
        r = self.inspect(['libexample'])
        self.assertFalse(r['complete'])
        self.assertEqual(r['missing'], ['example-data', 'libexample-dev'])
    def test_all_host_and_data_binaries_complete_source(self):
        self.assertTrue(self.inspect(['libexample', 'libexample-dev', 'example-data'])['complete'])
    def test_unknown_architecture_cannot_claim_completion(self):
        self.assertFalse(package_set('example deb libs optional', ['example'], 'powerpcspe', lambda *_: True)['complete'])
    def test_debian_parsed_package_list(self):
        parsed = [UserDict({'package': 'libexample-dev', 'package-type': 'deb',
                   'section': 'libdevel', 'priority': 'optional', '_other': 'arch=any'})]
        self.assertTrue(package_set(parsed, ['libexample-dev'], 'powerpcspe', lambda *_: True)['complete'])
        self.assertEqual(package_set(parsed, [], 'powerpcspe', lambda *_: True)['missing'], ['libexample-dev'])
    def test_udebs_are_installer_debt_not_apt_outputs(self):
        declared = self.declared + 'libexample-udeb udeb debian-installer optional arch=any\n'
        r = package_set(declared, ['libexample', 'libexample-dev', 'example-data'], 'powerpcspe',
                        lambda host, pattern: pattern in ('any', host))
        self.assertTrue(r['complete'])
        self.assertEqual(r['installer_udebs_missing'], ['libexample-udeb'])
    def test_split_build_halves(self):
        match = lambda host, pattern: pattern in ('any', host)
        arch = package_set(self.declared, ['libexample', 'libexample-dev'], 'powerpcspe', match, 'arch')
        self.assertTrue(arch['complete'])
        self.assertEqual(arch['arch_all_declared'], ['example-data'])
        indep = package_set(self.declared, ['example-data'], 'powerpcspe', match, 'indep')
        self.assertTrue(indep['complete'])
        self.assertFalse(package_set(self.declared, ['libexample'], 'powerpcspe', match, 'arch')['complete'])
    def test_empty_metadata_cannot_claim_completion(self):
        self.assertFalse(package_set('', ['example'], 'powerpcspe', lambda *_: True)['complete'])

if __name__ == '__main__': unittest.main()
