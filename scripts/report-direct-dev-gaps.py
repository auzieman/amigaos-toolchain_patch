#!/usr/bin/env python3
"""List direct -dev build dependency candidates absent from the verified SPE pool.

This is a review aid, not an installability decision. Architecture restrictions,
build profiles, alternatives, and transitive dependencies remain dose's authority.
"""
import argparse
import hashlib
import json
from pathlib import Path
from debian.deb822 import Packages, PkgRelation, Sources

p = argparse.ArgumentParser(description=__doc__)
for name in ('sources', 'spe-packages', 'output'):
    p.add_argument('--' + name, required=True, type=Path)
a = p.parse_args()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

with a.spe_packages.open() as stream:
    available = {item['Package'] for item in Packages.iter_paragraphs(stream, use_apt_pkg=False)}

gaps = []
with a.sources.open() as stream:
    for source in Sources.iter_paragraphs(stream, use_apt_pkg=False):
        for field in ('Build-Depends', 'Build-Depends-Arch'):
            if not source.get(field):
                continue
            for group in PkgRelation.parse_relations(source[field]):
                dev = [item for item in group if item['name'].endswith('-dev') and item.get('archqual') != 'native']
                if not dev or any(item['name'] in available for item in group):
                    continue
                gaps.append({'source': source['Package'], 'field': field,
                             'alternatives': [item['name'] for item in group],
                             'dev_candidates': [item['name'] for item in dev],
                             'restrictions_require_review': any(item.get('arch') or item.get('restrictions') for item in group)})

a.output.write_text(json.dumps({
    'kind': 'direct-dev-gap-candidates', 'solver_verdict': False,
    'sources_sha256': sha(a.sources), 'spe_packages_sha256': sha(a.spe_packages),
    'available_target_package_names': len(available), 'candidate_groups': gaps,
}, indent=2) + '\n')
