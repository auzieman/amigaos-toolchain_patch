#!/usr/bin/env python3
"""Simulate audited, patched DSC requests in an already configured APT environment.

Run inside a disposable environment with the audit's frozen indexes and package
pool. No source names are re-resolved against another source index.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--audit',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--sources',nargs='+')
a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
requests=a.audit/'build-requests.json';receipt=json.loads((a.audit/'receipt.json').read_text());assert receipt['build_requests_sha256']==sha(requests)
records=json.loads(requests.read_text())['requests'];selected=set(a.sources or [x['source'] for x in records]);assert selected <= {x['source'] for x in records}
summary={'schema':'tabor.reviewed-apt-probe.v1','build_requests_sha256':sha(requests),'items':[],'target_execution':False}
for request in records:
 name=request['source']
 if name not in selected:continue
 dsc=(a.audit/request['dsc']).resolve();assert dsc.is_relative_to(a.audit.resolve()) and sha(dsc)==request['sha256']
 command=['apt-get','--simulate','--no-install-recommends','--host-architecture',request['host_architecture'],'-P',request['profiles']]
 if request['binary_mode']=='indep-only':command+=['--indep-only']
 command+=['build-dep',str(dsc)]
 output=a.output/(name+'.json')
 subprocess.run([sys.executable,str(Path(__file__).with_name('report-apt-probe.py')),'--target',name,'--output',str(output),'--',*command],check=True)
 report=json.loads(output.read_text());summary['items'].append({'source':name,'version':request['version'],'dsc_sha256':request['sha256'],'apt_exit':report['exit_code'],'report_sha256':sha(output)})
summary['status']='ready' if all(x['apt_exit']==0 for x in summary['items']) else 'blocked'
(a.output/'receipt.json').write_text(json.dumps(summary,indent=2)+'\n')
sys.exit(0 if summary['status']=='ready' else 1)
