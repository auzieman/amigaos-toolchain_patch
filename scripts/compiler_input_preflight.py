"""Reject inconsistent SDK policy, native package inputs and foundation locks."""
import json
import re


def validate_compiler_inputs(project, defaults, policy):
    expected = policy['qualified_sdk_receipt_sha256']
    inputs = defaults.get('native_toolchain_inputs', [])
    if len(inputs) != 1:
        raise ValueError('Expected one explicit qualified native SPE SDK input')
    sdk = inputs[0]
    if (sdk.get('receipt') != policy['qualified_sdk_receipt']
            or sdk.get('receipt_sha256') != expected):
        raise ValueError('Native SDK input disagrees with qualified compiler receipt/path')
    lock = json.loads((project / defaults['base_lock']).read_text())
    version = lock['target_foundation']['sdk']
    if sdk.get('file') != 'tabor-spe-toolchain_' + version + '_amd64.deb':
        raise ValueError('Native SDK package version disagrees with foundation lock')
    packaging = project / 'packaging/tabor-spe-cross-build-essential/debian'
    changelog = (packaging / 'changelog').read_text()
    adapter = re.match(r'tabor-spe-cross-build-essential \(([^)]+)\)', changelog)
    if not adapter or defaults.get('cross_core_version') != adapter.group(1):
        raise ValueError('Cross-build adapter version disagrees with its Debian source')
    control = (packaging / 'control').read_text()
    if 'tabor-spe-toolchain:amd64 (= ' + version + ')' not in control:
        raise ValueError('Cross-build adapter selects a different SDK version')
