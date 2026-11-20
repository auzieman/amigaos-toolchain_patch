"""Check compiler provenance for reuse of already inspected target artifacts.

New compilation still uses the single qualified SDK/root selected by policy.
This check does not qualify a build root or bypass package/source inspection.
"""
def matches_qualified_compiler(record, policy):
    evidence = record.get('compiler', {})
    current = policy.get('qualified_sdk_receipt_sha256')
    if not (
        policy.get('qualification_status') == 'passed'
        and policy.get('required_gcc_major') == 14
        and current
        and evidence.get('gcc_major') == 14
    ):
        return False
    accepted = {current}
    for entry in policy.get('accepted_artifact_compilers', []):
        if (entry.get('review_status') == 'accepted'
                and entry.get('gcc_major') == 14
                and entry.get('abi_review') == 'unchanged'
                and entry.get('evidence')
                and entry.get('reason')
                and entry.get('sdk_receipt_sha256')):
            accepted.add(entry.get('sdk_receipt_sha256'))
    return bool(evidence.get('sdk_receipt_sha256') in accepted)
