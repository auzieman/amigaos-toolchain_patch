#!/usr/bin/env python3
import unittest
from compiler_provenance import matches_qualified_compiler


class ArtifactCompilerTests(unittest.TestCase):
    def setUp(self):
        self.policy = {
            'required_gcc_major': 14, 'qualification_status': 'passed',
            'qualified_sdk_receipt_sha256': 'new-sdk',
            'accepted_artifact_compilers': [{
                'sdk_receipt_sha256': 'prior-sdk', 'review_status': 'accepted',
                'gcc_major': 14, 'abi_review': 'unchanged',
                'evidence': 'review.md', 'reason': 'Compile-time ICE correction only'
            }]
        }

    def accepts(self, digest, major=14):
        return matches_qualified_compiler({'compiler': {
            'gcc_major': major, 'sdk_receipt_sha256': digest}}, self.policy)

    def test_current_sdk(self):
        self.assertTrue(self.accepts('new-sdk'))

    def test_reviewed_abi_compatible_sdk(self):
        self.assertTrue(self.accepts('prior-sdk'))

    def test_rejects_gcc8_and_unknown_identity(self):
        self.assertFalse(self.accepts('prior-sdk', 8))
        self.assertFalse(self.accepts('unknown-sdk'))
        self.assertFalse(matches_qualified_compiler({}, self.policy))

    def test_unaccepted_review(self):
        self.policy['accepted_artifact_compilers'][0]['review_status'] = 'pending'
        self.assertFalse(self.accepts('prior-sdk'))

    def test_abi_change_requires_rebuild(self):
        self.policy['accepted_artifact_compilers'][0]['abi_review'] = 'changed'
        self.assertFalse(self.accepts('prior-sdk'))

    def test_unqualified_current_foundation(self):
        self.policy['qualification_status'] = 'pending'
        self.assertFalse(self.accepts('new-sdk'))
        self.assertFalse(self.accepts('prior-sdk'))


if __name__ == '__main__':
    unittest.main()
