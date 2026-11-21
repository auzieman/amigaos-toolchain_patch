#!/usr/bin/env python3
"""Plan source intake for an explicit, reviewed source list (metadata only).

Companion to plan-port-dependency-intake.py for sources found by a closure audit
rather than a failed Debian solver run. The output directory has the same
receipt and source-intake-plan.json, so cache-port-dependency-sources.py caches
and hash-checks the archives unchanged. Versions come from the frozen
authenticated Sources indexes (newest across them, as the solver-driven planner
does); nothing is built.

  plan-reviewed-source-intake.py --source-indexes DIR --reviewed SOURCES.json \\
      --evidence CLOSURE.json --output DIR

SOURCES.json maps each source name to a concrete intake reason.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
from debian.deb822 import Sources
from debian.debian_support import Version

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for key in ['source-indexes', 'reviewed', 'evidence', 'output']:
    p.add_argument('--' + key, type=Path, required=True)
a = p.parse_args()
a.output.mkdir(exist_ok=False)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


indexes = json.loads((a.source_indexes / 'receipt.json').read_text())
reviewed = json.loads(a.reviewed.read_text())
assert reviewed and all(isinstance(v, str) and v.strip() for v in reviewed.values()), 'Every source needs a concrete intake reason'
r = {'status': 'preparing', 'base_lock_sha256': indexes['base_lock_sha256'],
     'audit_receipt_sha256': sha(a.evidence), 'evidence': 'closure audit (reviewed source list)',
     'source_index_receipt_sha256': sha(a.source_indexes / 'receipt.json'),
     'reviewed_producer_manifest_sha256': sha(a.reviewed),
     'target_execution': False, 'sources_built': False}
try:
    available = {}
    for i, entry in enumerate(indexes['source_indexes']):
        archive = a.source_indexes / (str(i) + '-Sources.xz')
        assert sha(archive) == entry['sha256']
        with lzma.open(archive, 'rt') as stream:
            for source in Sources.iter_paragraphs(stream, use_apt_pkg=False):
                name = source['Package']
                if name not in available or Version(source['Version']) > Version(available[name]['Version']):
                    available[name] = source
    missing = sorted(set(reviewed) - set(available))
    assert not missing, 'Reviewed sources absent from frozen Sources: ' + str(missing)
    plan = {'scope': 'Frozen reviewed source intake from a closure audit; metadata, not build readiness',
            'components': {n: {'version': available[n]['Version'], 'reason': reviewed[n]} for n in sorted(reviewed)}}
    (a.output / 'source-intake-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
    (a.output / 'candidate-Sources').write_text(''.join(str(available[n]) + '\n' for n in sorted(reviewed)))
    r.update(status='dependency-producer-intake-planned', discovered_sources=len(reviewed),
             limitation='Closure audits assume each source builds with Debian binary splits; the factory audit decides readiness.',
             plan_sha256=sha(a.output / 'source-intake-plan.json'))
except Exception as error:
    r.update(status='failed', error=str(error))
    raise
finally:
    (a.output / 'receipt.json').write_text(json.dumps(r, indent=2) + '\n')
