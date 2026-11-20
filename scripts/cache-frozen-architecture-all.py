#!/usr/bin/env python3
"""Cache unmodified Debian Architecture:all packages from authenticated metadata.

Candidate discovery follows names in seed/runtime dependency metadata only.
This does not solve dependencies or install anything; apt does that afterwards.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from debian.deb822 import Packages, PkgRelation
from debian.debian_support import Version
from download_transports import exact_file_cdn

p = argparse.ArgumentParser(description=__doc__)
for key in ('base', 'audit', 'archive', 'output'):
    p.add_argument('--' + key, type=Path, required=True)
p.add_argument('--seeds', nargs='+', required=True)
p.add_argument('--exact-file-cdn', action='store_true')
a = p.parse_args()
a.output.mkdir(exist_ok=False)
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
proof = json.loads((a.audit/'receipt.json').read_text())
assert proof['status'] == 'debian-dependency-audit-completed'
assert sha(a.audit/'NativePackages') == proof['native_packages_sha256']
origins = list(dict.fromkeys(x['url'].split('/dists/')[0] for x in proof['indexes']))
catalog = {}
with (a.audit/'NativePackages').open() as stream:
    for item in Packages.iter_paragraphs(stream):
        if item['Architecture'] != 'all':
            continue
        old = catalog.get(item['Package'])
        if not old or Version(item['Version']) > Version(old['Version']):
            catalog[item['Package']] = item
indexes = list(a.archive.glob('dists/*/*/binary-powerpcspe/Packages'))
assert len(indexes) == 1
with indexes[0].open() as stream:
    target = {x['Package']: x for x in Packages.iter_paragraphs(stream)}
def names(item):
    found = set()
    for key in ('Depends', 'Pre-Depends'):
        if not item.get(key):
            continue
        for group in PkgRelation.parse_relations(item[key]):
            found.update(x['name'] for x in group)
    return found
pending = set(a.seeds)
visited, chosen = set(), {}
while pending:
    name = pending.pop()
    if name in visited:
        continue
    visited.add(name)
    if name in target:
        pending.update(names(target[name]) - visited)
    elif name in catalog:
        chosen[name] = catalog[name]
        pending.update(names(catalog[name]) - visited)
record = dict(status='caching', method='Unmodified Debian Architecture:all binary reuse; apt owns installation',
              native_audit=dict(receipt=str((a.audit/'receipt.json').relative_to(a.base)),
                                receipt_sha256=sha(a.audit/'receipt.json'),
                                native_packages_sha256=sha(a.audit/'NativePackages')),
              archive_index_sha256=sha(indexes[0]), seeds=a.seeds, packages={}, failures=[])
def save():
    (a.output/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
save()
for name, item in sorted(chosen.items()):
    filename = Path(item['Filename'])
    assert not filename.is_absolute() and '..' not in filename.parts
    dest = a.output/filename.name
    partial = dest.with_suffix(dest.suffix+'.partial')
    urls = [origin+'/'+str(filename) for origin in origins]
    if a.exact_file_cdn:
        urls = list(dict.fromkeys([exact_file_cdn(url) for url in urls] + urls))
    try:
        for url in urls:
            with (a.output/'download.log').open('a') as log:
                code = subprocess.run(['curl', '--fail', '--location', '--silent', '--show-error',
                                       '--max-time', '45', '--retry', '1', url, '-o', str(partial)],
                                      stdout=log, stderr=log).returncode
            if code == 0 and partial.stat().st_size == int(item['Size']) and sha(partial) == item['SHA256']:
                partial.rename(dest)
                break
        assert dest.exists(), 'No transport returned the pinned package'
        arch = subprocess.check_output(['dpkg-deb', '-f', str(dest), 'Architecture'], text=True).strip()
        assert arch == 'all'
        record['packages'][dest.name] = dict(sha256=item['SHA256'], bytes=int(item['Size']),
            package=name, version=item['Version'], architecture='all', filename=item['Filename'])
    except Exception as error:
        record['failures'].append(dict(package=name, error=str(error)))
    save()
record['status'] = 'frozen-debian-architecture-all-cached' if not record['failures'] else 'partial-architecture-all-cache'
save()
print(json.dumps(dict(status=record['status'], packages=len(record['packages']), failures=record['failures'])))
raise SystemExit(bool(record['failures']))
