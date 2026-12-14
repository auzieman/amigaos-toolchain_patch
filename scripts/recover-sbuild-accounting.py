#!/usr/bin/env python3
"""Recover the Package-List accounting crash without rerunning successful sbuild."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from debian.deb822 import Dsc
from binary_package_completeness import package_set

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--receipt', type=Path, required=True)
p.add_argument('--inspector', type=Path, required=True)
a = p.parse_args()
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
original = a.receipt.read_bytes()
r = json.loads(original)
assert r['status'] == 'failed' and r.get('sbuild_exit') == 0
assert r.get('error') == "'list' object has no attribute 'splitlines'"
assert r.get('host_architecture') == 'powerpcspe'
assert r.get('packages')
for name, entry in r['packages'].items():
    assert Path(name).name == name
    assert sha(a.receipt.parent / name) == entry['sha256']
dscs = []
for path in (a.receipt.parent / 'sources').glob('*.dsc'):
    with path.open() as stream:
        d = Dsc(stream)
    if d['Version'] == r['source_version']:
        dscs.append((path, d))
assert len(dscs) == 1
_, d = dscs[0]
produced = [subprocess.check_output(['dpkg-deb', '-f', str(path), 'Package'], text=True).strip()
            for pattern in ('*.deb', '*.udeb') for path in a.receipt.parent.glob(pattern)]
def matches(host, pattern):
    return subprocess.run(['dpkg-architecture', '-a' + host, '-i' + pattern], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
r['package_set'] = package_set(d.get('Package-List', ''), produced, 'powerpcspe', matches, active_profiles=r.get('build_profiles'))
r['build_metadata'] = {x.name: sha(x) for pattern in ('*.changes', '*.buildinfo') for x in a.receipt.parent.glob(pattern)}
r['binary_output_mode'] = 'arch-only-binnmu' if r.get('binary_nmu') else 'arch-and-indep'
r['status'] = 'debian-packages-built-not-target-installed'
r.pop('error')
r['accounting_recovery'] = {'original_receipt_sha256': hashlib.sha256(original).hexdigest(), 'recipe_sha256': sha(Path(__file__)), 'recompiled': False}
backup = a.receipt.with_name('receipt-before-accounting-recovery.json')
with backup.open('xb') as stream:
    stream.write(original)
# Inspector reads a provisional receipt; the original remains failed until inspection passes.
candidate = a.receipt.with_name('receipt-accounting-candidate.json')
candidate.write_text(json.dumps(r, indent=2) + '\n')
inspection = a.receipt.parent / 'payload-inspection.json'
subprocess.run([sys.executable, str(a.inspector), '--receipt', str(candidate), '--output', str(inspection)], check=True)
r['payload_inspection_sha256'] = sha(inspection)
a.receipt.write_text(json.dumps(r, indent=2) + '\n')
print(json.dumps({'package': r['package'], 'produced': len(produced), 'complete': r['package_set']['complete'], 'missing': r['package_set']['missing']}))
