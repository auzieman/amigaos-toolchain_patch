#!/usr/bin/env python3
"""Pin one successful compiled source build per registered recipe for archive review.

This selects recorded outputs, not dependency solutions. apt must validate and
install the resulting archive. No files are moved and no missing packages invented.
"""
import argparse
import hashlib
import json
from pathlib import Path
from distribution_artifacts import check_receipt

p = argparse.ArgumentParser(description=__doc__)
for name in ('project', 'base', 'output'):
    p.add_argument('--' + name, type=Path, required=True)
p.add_argument('--additional-receipt', action='append', default=[], help='Explicit qualified final runtime receipt outside the ordinary source inventory')
a = p.parse_args()
a.output.mkdir(exist_ok=False)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
policy = json.loads((a.project/'profiles/compiler-policy.json').read_text())
profile = json.loads((a.project/'profiles/images/debian-package-builder.json').read_text())
registry = json.loads((a.project/'profiles/port-package-overrides.json').read_text())['packages']
selected, excluded = {}, []
for path in sorted((a.base/'work').glob('*/receipt.json'),
                   key=lambda p: (p.stat().st_mtime_ns, str(p)), reverse=True):
    try:
        record = json.loads(path.read_text())
    except (ValueError, OSError):
        continue
    if record.get('status') != 'debian-packages-built-not-target-installed':
        continue
    name = record.get('package')
    if name not in profile['packages']:
        continue
    reason = None
    try:
        check_receipt(record, policy)
    except ValueError as error:
        reason = str(error)
    options = registry.get(name, {})
    settings = {**profile, **profile.get('package_inputs', {}).get(name, {})}
    component = json.loads((a.project/settings['source_lock']).read_text())['components'][name]
    spec = json.loads((a.project/options['spec']).read_text()) if options.get('spec') else {}
    patch = spec.get('source_patch', {})
    expected_version = patch.get('version', component['version'])
    if record.get('source_version') != expected_version:
        reason = 'Source version differs from registered recipe'
    if record.get('binary_nmu', 0) != options.get('binary_nmu', 0):
        reason = 'Binary revision differs from explicit registered rebuild request'
    if set(record.get('build_profiles', 'cross,nocheck').split(',')) != set(options.get('build_profiles', 'cross,nocheck').split(',')):
        reason = 'Build profiles differ from selected final recipe'
    if patch and record.get('patched_source', {}).get('patch_sha256') != patch['sha256']:
        reason = 'Packaging patch differs from selected recipe'
    inspection = path.parent/'payload-inspection.json'
    if not inspection.exists() or record.get('payload_inspection_sha256') != sha(inspection):
        reason = 'Payload inspection missing or changed'
    if name in selected:
        reason = reason or 'Another qualified complete source receipt already selected'
    if reason:
        excluded.append(dict(source=name, receipt=str(path.relative_to(a.base)), reason=reason))
        continue
    selected[name] = dict(source=name, receipt=str(path.relative_to(a.base)), receipt_sha256=sha(path))
for relative in a.additional_receipt:
    path = (a.base/relative).resolve()
    if not path.is_relative_to(a.base.resolve()):
        raise ValueError('Additional receipt escapes the build area')
    record = json.loads(path.read_text())
    check_receipt(record, policy)
    name = record['package']
    if name in selected:
        raise ValueError('Additional source already selected: ' + name)
    selected[name] = dict(source=name, receipt=str(path.relative_to(a.base)), receipt_sha256=sha(path))
manifest = dict(schema=1, architectures=['powerpcspe'], suite='tabor-trixie',
                components=['main'], status='GCC14 compiled candidate; apt installation and boot unvalidated',
                inputs=[dict(receipt=x['receipt'], receipt_sha256=x['receipt_sha256'],
                             kind='debian-build', component='main') for _, x in sorted(selected.items())])
(a.output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
(a.output/'selection-review.json').write_text(json.dumps(dict(
    selected=list(selected.values()), excluded=excluded, recipe_sha256=sha(Path(__file__)),
    compiler_policy_sha256=sha(a.project/'profiles/compiler-policy.json'),
    registry_sha256=sha(a.project/'profiles/port-package-overrides.json'),
    rule='Most recent successful whole-source receipt matching the registered final recipe; selection pinned in manifest'), indent=2)+'\n')
print(json.dumps(dict(selected_sources=len(selected), excluded_receipts=len(excluded),
                     manifest_sha256=sha(a.output/'manifest.json'))))
