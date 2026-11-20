from pathlib import Path
import json,hashlib,os
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
b=Path('/srv/data1/tabor-build/linux-live-001/work')
required=['xserver-xorg-core','xserver-xorg-video-fbdev','xserver-xorg-video-amdgpu','xserver-xorg-input-libinput','xinit','xterm','enlightenment','terminology','libefl-all-dev','libevas1','libelementary1','libgl1','libglx-mesa0','libgl1-mesa-dri','mesa-utils','dbus','dbus-user-session','libpam-systemd','systemd-sysv','udev','openssh-server','fonts-dejavu-core']
files={};accepted={};counts={};failures=[]
for p in b.glob('*/*.deb'):
 name=p.name.split('_')[0]
 if p.name.endswith(('_powerpcspe.deb','_all.deb')): files.setdefault(name,[]).append(str(p))
for p in b.glob('*/receipt.json'):
 try:d=json.loads(p.read_text())
 except (ValueError,OSError):continue
 status=d.get('status','unknown');counts[status]=counts.get(status,0)+1
 if status=='debian-packages-built-not-target-installed' and not d.get('build_root_only'):
  for name,meta in d.get('packages',{}).items():
   if not name.endswith(('_powerpcspe.deb','_all.deb')):continue
   f=p.parent/name
   if f.is_file():accepted.setdefault(name.split('_')[0],[]).append({'file':str(f),'sha256':meta.get('sha256'),'receipt':str(p),'compiler_provenance':'requires receipt inspection; not assumed GCC14'})
 if any('-'+x+'-' in '-'+p.parent.name+'-' for x in ['efl','e17','xorg-server','mesa','terminology']) and status!='debian-packages-built-not-target-installed':
  failures.append({'run':p.parent.name,'status':status,'error':str(d.get('error',d.get('diagnostics',d.get('missing_build_dependencies',''))))[:700]})
report={'status':'incomplete-package-set','target':'powerpcspe','direct_package_files':sum(map(len,files.values())),'unique_binary_names_with_files':len(files),'unique_binary_names_in_success_receipts':len(accepted),'required_packages':{n:{'files':files.get(n,[]),'successful_receipt_outputs':accepted.get(n,[])} for n in required},'relevant_receipts':failures,'receipt_status_counts':counts,'limitations':['No installation or target execution','Presence is not dependency closure or payload/hash acceptance','Top-level build output inventory; signed archive checked separately','No GCC14 attribution inferred from filename']}
out=Path('/home/owner/desktop-readiness-20261108');out.mkdir(exist_ok=True)
(out/'inventory.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['direct_package_files','unique_binary_names_with_files','unique_binary_names_in_success_receipts']}))
for n in required: print(n, 'files='+str(len(files.get(n,[]))), 'successful_receipts='+str(len(accepted.get(n,[]))))
print('Relevant failed receipts:',len(failures))
