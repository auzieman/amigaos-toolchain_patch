#!/usr/bin/env python3
"""Finite handoff between existing Debian-driven build rounds; no dependency decisions."""
import json,subprocess,time
from pathlib import Path
B=Path('/srv/data1/tabor-build/linux-live-001')
P=B/'submissions/netinstall-chain-20261115-006/project'
OUT=B/'work/netinstall-chain-controller-20261115-006'
OUT.mkdir(exist_ok=False)
state={'status':'waiting-for-current-round','rounds':[],'target_accepted':False}
def save(): (OUT/'receipt.json').write_text(json.dumps(state,indent=2)+'\n')
def accepted():
 found=set()
 for f in (B/'work').glob('*/receipt.json'):
  try:r=json.loads(f.read_text())
  except (OSError,ValueError):continue
  if r.get('status')=='debian-packages-built-not-target-installed':found.add(str(f))
 return found
def run(name,plan):
 state['status']='running';state['active_round']=name;save()
 out=B/'work'/name
 args=['python3',str(P/'scripts/run-port-build.py'),'--project',str(P),'--base',str(B),'--plan',str(P/plan),'--native-audit',str(B/'work/debian-dependency-audit-009'),'--output',str(out)]
 with (OUT/(name+'.log')).open('w') as log:subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,check=True)
 r=json.loads((out/'receipt.json').read_text());assert r['status'] in ['completed-with-fallout','selected-build-stages-completed'],r['status']
 state['rounds'].append({'name':name,'status':r['status'],'fallout_count':len(r['fallout'])});save()
try:
 save();deadline=time.monotonic()+43200
 while True:
  r=json.loads((B/'work/port-gir-progress-20261115-005/receipt.json').read_text())
  if r['status'] in ['completed-with-fallout','selected-build-stages-completed']:break
  assert r['status']=='running',r['status']
  assert time.monotonic()<deadline,'Current round wait exceeded 12 hours'
  time.sleep(10)
 before=accepted()
 run('port-netinstall-chain-20261115-006','profiles/sbuild/netinstall-chain.json')
 run('port-prerequisite-chain-20261115-006','profiles/sbuild/gir-progress.json')
 added=sorted(accepted()-before);state['new_accepted_receipts']=added;save()
 if added:run('port-netinstall-recheck-20261115-006','profiles/sbuild/netinstall-chain.json')
 state.update(status='completed-needs-blocker-review',active_round=None);save()
except BaseException as e:
 state.update(status='infrastructure-failed',error=str(e));save();raise
