from pathlib import Path
import subprocess,time,json,sys
w=Path(__file__).resolve().parent
remote=['python3','lab/consolidation-20261002/r730-prep-20261031/remote.py']
path='/srv/data1/tabor-build/linux-live-001/work/mesa-gcc14-combined-20261113-001/qualification-002/receipt.json'
last=None
for i in range(180):
 p=subprocess.run(remote+['cat '+path],capture_output=True,text=True,timeout=20)
 if p.returncode==0:
  r=json.loads(p.stdout);status=r['status']
  if status!=last:print(status,flush=True);last=status
  if status=='failed':print(r.get('error'),flush=True);sys.exit(1)
  if status=='offline-qualified-runtime-not-deployed':
   subprocess.run(['python3',str(w/'stage-combined-runtime.py')],check=True);break
 time.sleep(10)
else:raise SystemExit('Build/qualification still pending after30 minutes; no deployment.')
