#!/usr/bin/env python3
"""Read pinned Debian packaging before compilation; never execute package rules."""
import json,tarfile,hashlib,re
from pathlib import Path
B=Path('/srv/data1/tabor-build/linux-live-001');P=B/'submissions/netinstall-chain-20261115-006/project';O=B/'work/netinstall-source-review-20261115-006';O.mkdir(exist_ok=False)
profile=json.loads((P/'profiles/images/debian-package-builder.json').read_text());plan=json.loads((P/'profiles/sbuild/netinstall-chain.json').read_text());records=[]
for name in plan['packages']:
 settings={**profile,**profile.get('package_inputs',{}).get(name,{})};lock=json.loads((P/settings['source_lock']).read_text());component=lock['components'].get(name);record={'source':name,'files':[]};records.append(record)
 if not component:record['status']='missing-lock';continue
 record['version']=component['version'];archive=next((f for f in component['files'] if '.debian.tar.' in f['filename']),None)
 if not archive:record['status']='native-source-needs-separate-inspection';continue
 path=B/settings['source_cache']/archive['filename']
 if not path.exists():record['status']='missing-cached-packaging';continue
 assert hashlib.sha256(path.read_bytes()).hexdigest()==archive['sha256'],path
 record['archive_sha256']=archive['sha256'];dest=O/name;dest.mkdir()
 with tarfile.open(path) as tar:
  for member in tar.getmembers():
   normalized=member.name.removeprefix('./')
   if normalized not in ['debian/control','debian/control.in','debian/rules']:continue
   if not member.isfile():continue
   raw=tar.extractfile(member).read();f=dest/normalized.replace('/','-');f.write_bytes(raw)
   text=raw.decode(errors='replace');record['files'].append({'path':str(f.relative_to(O)),'sha256':hashlib.sha256(raw).hexdigest()})
   if normalized=='debian/rules':record['cross_and_bootstrap_review_lines']=[x for x in text.splitlines() if re.search('DEB_BUILD_PROFILES|DEB_HOST_ARCH|DEB_BUILD_ARCH|stage1|nogir|nocheck|nopython|nobluetooth',x)]
 record['status']='packaging-inspected'
(O/'receipt.json').write_text(json.dumps({'status':'completed','scope':'Pinned original Debian packaging inspection, not patch application or build acceptance','sources':records},indent=2)+'\n')
