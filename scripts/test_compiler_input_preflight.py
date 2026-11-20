#!/usr/bin/env python3
import json
from pathlib import Path
import unittest
from compiler_input_preflight import validate_compiler_inputs


class CompilerInputTests(unittest.TestCase):
    def setUp(self):
        self.project = Path(__file__).resolve().parents[1]
        self.policy = json.loads((self.project/'profiles/compiler-policy.json').read_text())
        self.defaults = json.loads((self.project/'profiles/sbuild/libx11.json').read_text())

    def test_current_inputs(self):
        validate_compiler_inputs(self.project, self.defaults, self.policy)

    def test_stale_native_receipt(self):
        self.defaults['native_toolchain_inputs'][0]['receipt_sha256'] = 'old-sdk'
        with self.assertRaisesRegex(ValueError, 'receipt/path'):
            validate_compiler_inputs(self.project, self.defaults, self.policy)

    def test_stale_native_version(self):
        self.defaults['native_toolchain_inputs'][0]['file'] = 'tabor-spe-toolchain_old_amd64.deb'
        with self.assertRaisesRegex(ValueError, 'foundation lock'):
            validate_compiler_inputs(self.project, self.defaults, self.policy)


    def test_stale_adapter_version(self):
        self.defaults['cross_core_version'] = 'old-adapter'
        with self.assertRaisesRegex(ValueError, 'adapter version'):
            validate_compiler_inputs(self.project, self.defaults, self.policy)


if __name__ == '__main__':
    unittest.main()
