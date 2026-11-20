import subprocess,json,pathlib,hashlib
base=pathlib.Path('/srv/data1/tabor-build/linux-live-001/work')
parent=base/'mesa-array-color-20261113-001';dest=base/'mesa-const-upload-20261113-001'
assert not dest.exists()
print(pathlib.Path('/proc/meminfo').read_text().splitlines()[2]);print(subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True))
dest.mkdir()
for name in ['mesa-source','build','spe-cross.ini','native-constant-array.shader_test']:
 subprocess.run(['cp','-a','--reflink=auto',str(parent/name),str(dest/name)],check=True)
source=dest/'mesa-source/src/gallium/drivers/radeonsi/si_get.c'
old=source.read_text();new=old.replace('   caps->prefer_real_buffer_in_constbuf0 = true;', '   /* Native BE constants must pass through si_upload_const_buffer, which\n    * serializes LE32. The state-tracker mapped-buffer shortcut copies native bytes.\n    */\n   caps->prefer_real_buffer_in_constbuf0 = !UTIL_ARCH_BIG_ENDIAN;')
assert old!=new
import difflib
patches={'be-constant-upload.patch': ''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/src/gallium/drivers/radeonsi/si_get.c',tofile='b/src/gallium/drivers/radeonsi/si_get.c'))}
for name,body in patches.items():
 p=dest/name;p.write_text(body)
 subprocess.run(['git','apply','--check',str(p)],cwd=dest/'mesa-source',check=True)
 subprocess.run(['git','apply',str(p)],cwd=dest/'mesa-source',check=True)
r=json.loads((parent/'receipt.json').read_text());argv=r['argv']
argv=[x.replace(str(parent),str(dest)).replace('tabor-mesa-array-color-20261113-001','tabor-mesa-const-upload-20261113-001') for x in argv]
argv[-1]='set -eu\nw=/work/radeonsi-aco-20261109-001\ntrap \'r=$?; echo "$r" > "$w/build.exit"\' EXIT\nninja -C "$w/build" -j2 > "$w/build.log" 2>&1\nDESTDIR="$w/output" ninja -C "$w/build" install > "$w/install.log" 2>&1\n'
p=subprocess.run(argv,capture_output=True,text=True);print(p.stdout,p.stderr)
r={'parent':str(parent),'target_gcc':r['target_gcc'],'patches':{n:hashlib.sha256(s.encode()).hexdigest() for n,s in patches.items()},'argv':argv,'status':'building' if p.returncode==0 else 'launch-failed','diagnostic_only':True,'render_fix_claimed':False}
(dest/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');assert p.returncode==0
