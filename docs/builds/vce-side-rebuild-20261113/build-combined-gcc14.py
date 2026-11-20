from pathlib import Path
import subprocess,json,hashlib,configparser,shlex
b=Path('/srv/data1/tabor-build/linux-live-001/work');w=b/'mesa-gcc14-combined-20261113-001';w.mkdir(exist_ok=False)
parent=b/'f2f-contract-20261109-001'
subprocess.run(['cp','-a','--reflink=auto',str(parent/'mesa-source'),str(w/'mesa-source')],check=True)
patches=[b/'mesa-chain-endian-review-20261113-002/fix-native-be-chained-ib-fetch.patch',b/'mesa-vm-parser-review-20261113-002/0001-ac-debug-retain-vm-fault-header-across-metadata.patch']
records=[]
for i,p in enumerate(patches):
 dst=w/(str(i+1)+'-'+p.name);dst.write_bytes(p.read_bytes())
 subprocess.run(['git','apply','--check',str(dst)],cwd=w/'mesa-source',check=True)
 subprocess.run(['git','apply',str(dst)],cwd=w/'mesa-source',check=True)
 records.append({'file':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
cross=(parent/'spe-cross.ini').read_text().replace("ar = '/tools/bin/powerpc-linux-gnuspe-ar'","ar = 'powerpc-linux-gnu-ar'")
(w/'spe-cross.ini').write_text(cross)
root=json.loads((b/'gcc14-shared-buildd-20261113-006/receipt.json').read_text())['shared_sdk'];sdk=Path(root['path'])
version=subprocess.check_output([str(sdk/'bin/powerpc-linux-gnuspe-gcc'),'-dumpfullversion'],text=True).strip();assert version.startswith('14.')
cfg=configparser.ConfigParser();cfg.read(parent/'build/meson-private/cmd_line.txt');options=['-D'+k+'='+v for k,v in cfg['options'].items()]
# Existing ABI/dependency staging is retained read-only for this isolated
# diagnostic build; outputs are not distribution package acceptance.
inside='/work/radeonsi-aco-20261109-001'
setup=['meson','setup',inside+'/build',inside+'/mesa-source','--cross-file',inside+'/spe-cross.ini',*options]
script='set -eu\nw='+inside+'\ntrap \'r=$?; echo "$r" > "$w/build.exit"\' EXIT\n/tools/bin/powerpc-linux-gnuspe-gcc -dumpfullversion > "$w/compiler-version.txt"\n'+shlex.join(setup)+' > "$w/configure.log" 2>&1\nninja -C "$w/build" -j2 > "$w/build.log" 2>&1\nDESTDIR="$w/output" ninja -C "$w/build" install > "$w/install.log" 2>&1\n'
image='sha256:0434a7f8dfeec379cd81d334e2a2eaa02208653e494d56334bcc486950be8a49'
cmd=['docker','run','-d','--name','tabor-mesa-gcc14-combined-20261113-001','--cpus=2','--memory=6g','--network=none','-v',str(w)+':'+inside,'-v',str(b/'mesa-3d-contracts-20261109-001/stage')+':'+inside+'/stage:ro','-v',str(sdk)+':/tools:ro','-v',str(sdk/'sysroot')+':/sysroot:ro','--entrypoint','sh',image,'-c',script]
p=subprocess.run(cmd,capture_output=True,text=True)
r={'status':'build-launched' if p.returncode==0 else 'launch-failed','parent_source':str(parent/'mesa-source'),'patches':records,'target_gcc':version,'sdk_receipt_sha256':root['sdk_receipt_sha256'],'tools_image':image,'argv':cmd,'stdout':p.stdout,'stderr':p.stderr,'target_packages_rebuilt':False,'diagnostic_only':True,'hardware_render_tested':False}
(w/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(p.stdout,p.stderr);assert p.returncode==0
