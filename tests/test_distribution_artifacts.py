import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distribution_artifacts import check_receipt, admit_binary


class DistributionAdmission(unittest.TestCase):
    def setUp(self):
        self.policy = dict(qualification_status='passed', required_gcc_major=14,
                           qualified_sdk_receipt_sha256='qualified')
        self.record = dict(status='debian-packages-built-not-target-installed',
                           compiler=dict(gcc_major=14, sdk_receipt_sha256='qualified'),
                           package_set=dict(complete=True))

    def test_qualified_build(self):
        check_receipt(self.record, self.policy)

    def test_incomplete_binary_set(self):
        for completeness in ({}, {'complete': False}):
            with self.subTest(completeness=completeness), self.assertRaises(ValueError):
                check_receipt(dict(self.record, package_set=completeness), self.policy)

    def test_unqualified_compiler(self):
        for compiler in ({}, dict(gcc_major=8, sdk_receipt_sha256='qualified'),
                         dict(gcc_major=14, sdk_receipt_sha256='unknown')):
            with self.subTest(compiler=compiler), self.assertRaises(ValueError):
                check_receipt(dict(self.record, compiler=compiler), self.policy)

    def test_native_indep_half_needs_no_target_compiler(self):
        indep = dict(self.record, compiler={}, binary_output_mode='indep-only', host_architecture='amd64')
        check_receipt(indep, self.policy)
        with self.assertRaises(ValueError):
            check_receipt(dict(indep, host_architecture='powerpcspe'), self.policy)

    def test_incomplete_runtime(self):
        for extra in (dict(build_root_only=True), dict(required_full_rebuild=True),
                      dict(bootstrap=True), dict(bootstrap_assembly=True),
                      dict(build_profiles='cross,nocheck,stage2')):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                check_receipt(dict(self.record, **extra), self.policy)

    def test_identical_copy_is_allowed(self):
        selected = {}
        for receipt in ('round-a', 'round-b'):
            admit_binary(selected, 'libc6', 'powerpcspe', '2.41', 'same-bytes', receipt)
        self.assertEqual(len(selected), 1)

    def test_version_and_same_version_byte_conflicts(self):
        for version, digest in (('2.40', 'old'), ('2.41', 'different-build')):
            selected = {}
            admit_binary(selected, 'libc6', 'powerpcspe', '2.41', 'accepted', 'round-a')
            with self.subTest(version=version), self.assertRaises(ValueError):
                admit_binary(selected, 'libc6', 'powerpcspe', version, digest, 'round-b')


if __name__ == '__main__':
    unittest.main()
