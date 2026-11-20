import subprocess,json,pathlib,hashlib
base=pathlib.Path('/srv/data1/tabor-build/linux-live-001/work')
parent=base/'mesa-compute-le-20261113-001';dest=base/'mesa-array-color-20261113-001'
assert not dest.exists()
print(pathlib.Path('/proc/meminfo').read_text().splitlines()[2]);print(subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True))
dest.mkdir()
for name in ['mesa-source','build','spe-cross.ini']:
 subprocess.run(['cp','-a','--reflink=auto',str(parent/name),str(dest/name)],check=True)
source=dest/'mesa-source/src/amd/common/ac_formats.c'
old=source.read_text();new=old.replace('      /* 16-bit buffers. */','      /* Byte arrays use the endian-aware Mesa/pipe layout, as in r600. */\n      case V_028C70_COLOR_8_8:\n      case V_028C70_COLOR_8_8_8_8:\n         return V_028C70_ENDIAN_NONE;\n\n      /* 16-bit buffers. */',1)
start=new.index('      /* 16-bit buffers. */',new.index('ac_colorformat_endian_swap'))
new=new[:start]+new[start:].replace('      case V_028C70_COLOR_8_8:\n','',1).replace('      case V_028C70_COLOR_8_8_8_8:\n','',1)
assert old!=new
import difflib
patches={'array-color-endian.patch': ''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/src/amd/common/ac_formats.c',tofile='b/src/amd/common/ac_formats.c'))}
for name,body in patches.items():
 p=dest/name;p.write_text(body)
 subprocess.run(['git','apply','--check',str(p)],cwd=dest/'mesa-source',check=True)
 subprocess.run(['git','apply',str(p)],cwd=dest/'mesa-source',check=True)
r=json.loads((parent/'receipt.json').read_text());argv=r['argv']
argv=[x.replace(str(parent),str(dest)).replace('tabor-mesa-compute-le-20261113-001','tabor-mesa-array-color-20261113-001') for x in argv]
argv[-1]='set -eu\nw=/work/radeonsi-aco-20261109-001\ntrap \'r=$?; echo "$r" > "$w/build.exit"\' EXIT\nninja -C "$w/build" -j2 > "$w/build.log" 2>&1\nDESTDIR="$w/output" ninja -C "$w/build" install > "$w/install.log" 2>&1\n'
p=subprocess.run(argv,capture_output=True,text=True);print(p.stdout,p.stderr)
r={'parent':str(parent),'target_gcc':r['target_gcc'],'patches':{n:hashlib.sha256(s.encode()).hexdigest() for n,s in patches.items()},'argv':argv,'status':'building' if p.returncode==0 else 'launch-failed','diagnostic_only':True,'render_fix_claimed':False}
(dest/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');assert p.returncode==0
