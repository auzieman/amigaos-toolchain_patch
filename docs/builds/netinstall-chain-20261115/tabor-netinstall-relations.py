#!/usr/bin/env python3
"""Explain every declared netinstall build relation with Debian dose."""
import json,subprocess,time,hashlib
from pathlib import Path
from debian.deb822 import Sources,PkgRelation
import yaml
b=Path('/srv/data1/tabor-build/linux-live-001/work');audit=b/'netinstall-whole-audit-20261115-006';out=b/'netinstall-relations-20261115-006';out.mkdir(exist_ok=False)
r={'status':'waiting-for-whole-source-audit','scope':'Individual relation coverage, not combined coinstallability or target acceptance'}
def save():(out/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
try:
 save();deadline=time.monotonic()+3600
 while not (audit/'receipt.json').exists():
  assert time.monotonic()<deadline;time.sleep(10)
 parent=json.loads((audit/'receipt.json').read_text());assert parent['status']=='debian-dependency-audit-completed'
 r['parent_sha256']=hashlib.sha256((audit/'receipt.json').read_bytes()).hexdigest();r['status']='checking';save()
 groups={};mapping={}
 with (audit/'Sources').open() as f:
  for src in Sources.iter_paragraphs(f):
   name=src['Package'];profiles=parent['source_profiles'][name]
   for field in ['Build-Depends','Build-Depends-Arch']:
    for i,relation in enumerate(PkgRelation.parse_relations(src.get(field,''))):
     n='probe-'+name+'-'+field.lower()+'-'+str(i);expr=PkgRelation.str([relation]);rec=Sources();rec['Package']=n;rec['Version']='1';rec['Architecture']=src['Architecture'];rec[field]=expr
     for conflict in ['Build-Conflicts','Build-Conflicts-Arch']:
      if src.get(conflict):rec[conflict]=src[conflict]
     groups.setdefault(profiles,[]).append(str(rec)+'\n');mapping[n]={'source':name,'version':src['Version'],'field':field,'relation':expr,'profiles':profiles}
 failures=[]
 for i,(profiles,records) in enumerate(groups.items()):
  sources=out/('Sources-'+str(i));sources.write_text(''.join(records));report=out/('report-'+str(i)+'.yaml')
  cmd=['dose-builddebcheck','--deb-native-arch=amd64','--deb-host-arch=powerpcspe','--deb-profiles='+profiles,'--deb-drop-b-d-indep','--deb-emulate-sbuild','--failures','--explain',str(audit/'NativePackages'),str(audit/'SpePackages'),str(sources)]
  with report.open('w') as stdout,(out/('dose-'+str(i)+'.log')).open('w') as stderr:rc=subprocess.run(cmd,stdout=stdout,stderr=stderr).returncode
  assert rc in [0,1],rc
  for item in yaml.load(report.read_text(),Loader=yaml.BaseLoader).get('report',[]):failures.append({**mapping[item['package']],'reasons':item.get('reasons',[])})
 (out/'blocking-relations.json').write_text(json.dumps(failures,indent=2)+'\n')
 r.update(status='completed',checked_relations=len(mapping),blocked_relations=len(failures),blocked_sources=len(set(x['source'] for x in failures)));save()
except BaseException as e:r.update(status='failed',error=str(e));save();raise
