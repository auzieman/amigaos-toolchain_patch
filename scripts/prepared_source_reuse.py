"""Verify retained Debian source preparation; never modify its artifacts."""
import hashlib,json
from pathlib import Path

def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify_prepared(base, entry, component, spec):
    from debian.deb822 import Dsc
    base=Path(base).resolve()
    receipt=(base/entry['receipt']).resolve()
    if not receipt.is_relative_to(base) or sha(receipt)!=entry['receipt_sha256']:
        raise ValueError('Prepared source receipt differs')
    record=json.loads(receipt.read_text())
    if record.get('status')!='debian-source-prepared-not-built' or record.get('package')!=spec['package'] or record.get('source_inputs')!=component['files']:
        raise ValueError('Prepared source identity differs')
    patch=spec.get('source_patch')
    if patch and (record.get('patched_source',{}).get('patch_sha256')!=patch['sha256'] or record.get('source_version')!=patch['version']):
        raise ValueError('Prepared source patch/version differs')
    series=spec.get('quilt_patch_series')
    if series and record.get('patched_source',{}).get('quilt_series')!=series:
        raise ValueError('Prepared quilt series differs')
    item=record['prepared_source'];dsc=(receipt.parent/item['path']).resolve()
    if not dsc.is_relative_to(base) or sha(dsc)!=item['sha256']:
        raise ValueError('Prepared DSC differs')
    with dsc.open() as stream:
        members=Dsc(stream)['Checksums-Sha256']
    for member in members:
        f=(dsc.parent/member['name']).resolve()
        if Path(member['name']).name!=member['name'] or not f.is_relative_to(base) or sha(f)!=member['sha256'] or f.stat().st_size!=int(member['size']):
            raise ValueError('Prepared source member differs: '+member['name'])
    return dsc,record
