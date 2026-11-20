from pathlib import Path
import subprocess,re,json,hashlib
b=Path('/srv/data1/tabor-build/linux-live-001/work');w=b/'mesa-array-color-20261113-001';p=w/'mesa-source/src/amd/common/ac_formats.c';old=(b/'mesa-compute-le-20261113-001/mesa-source/src/amd/common/ac_formats.c').read_text();new=p.read_text()
def extract(s):
 a=s.index('ac_colorformat_endian_swap(uint32_t colorformat)');z=s.index('\nuint32_t',a);return 'unsigned int\n'+s[a:z]
o,n=extract(old),extract(new);names=sorted(set(re.findall(r'V_028C70_[A-Z0-9_]+',o)));defs='\n'.join('#define '+v+' '+str(i+1) for i,v in enumerate(names))
main='int main(void) {\n'
for name in names:
 if '_COLOR_' not in name:continue
 main+='if (old_swap('+name+') != new_swap('+name+')) { differences++; if ('+name+' != V_028C70_COLOR_8_8 && '+name+' != V_028C70_COLOR_8_8_8_8) return 1; }\n'
main+='return differences != (UTIL_ARCH_BIG_ENDIAN ? 2 : 0); }\n'
for be in [0,1]:
 s='#include <stdint.h>\n#define UTIL_ARCH_BIG_ENDIAN '+str(be)+'\n'+defs+'\nint differences;\n'+o.replace('ac_colorformat_endian_swap','old_swap')+n.replace('ac_colorformat_endian_swap','new_swap')+main
 f=w/('format-contract-'+str(be)+'.c');f.write_text(s);exe=f.with_suffix('');subprocess.run(['cc','-Wall','-Werror',str(f),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
result={'passed':True,'checked_endian_branches':['LE','BE'],'only_changed_formats':['COLOR_8_8','COLOR_8_8_8_8'],'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'gpu_execution_tested':False};(w/'format-contract.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));print((w/'array-color-endian.patch').read_text())
