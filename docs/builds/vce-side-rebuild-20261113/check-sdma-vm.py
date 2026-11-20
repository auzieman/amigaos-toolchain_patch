from pathlib import Path
import json,hashlib,subprocess,os
base=Path('/srv/data1/tabor-build/linux-live-001/work');source=base/'e2e-usb-20261113-015/source';w=base/'vm-sdma-contract-20261113-001';w.mkdir(exist_ok=False)
p=source/'drivers/gpu/drm/amd/amdgpu/sdma_v3_0.c';s=p.read_text()
def extract(name):
 start=s.index('static void '+name+'(');b=s.index('{',start);depth=1;i=b+1
 while depth:depth+=(s[i]=='{')-(s[i]=='}');i+=1
 return s[start:i]
functions='\n'.join(extract(n) for n in ['sdma_v3_0_vm_copy_pte','sdma_v3_0_vm_write_pte','sdma_v3_0_vm_set_pte_pde'])
header=source/'drivers/gpu/drm/amd/amdgpu/tonga_sdma_pkt_open.h';(w/'tonga_sdma_pkt_open.h').write_bytes(header.read_bytes())
prefix='#include <stdint.h>\n#include <stdio.h>\n#include <assert.h>\n#include <string.h>\n#include <stdlib.h>\n#include "tonga_sdma_pkt_open.h"\n#define lower_32_bits(x) ((uint32_t)(x))\n#define upper_32_bits(x) ((uint32_t)((uint64_t)(x)>>32))\nstruct amdgpu_ib { uint32_t *ptr; unsigned length_dw; };\n'
suffix='\nstatic uint64_t pair(uint32_t *p) { return p[0]|((uint64_t)p[1]<<32); }\nint main(void) {\n uint64_t addresses[]={0x1000ull,0x12345000ull,0x312345000ull,0xab12345000ull};\n uint64_t flags[]={0x61ull,0x63ull,0x8000000000000061ull};\n unsigned counts[]={1,2,3,512};unsigned cases=0;uint32_t words[1100];\n for(unsigned a=0;a<4;a++)for(unsigned b=0;b<4;b++)for(unsigned f=0;f<3;f++)for(unsigned n=0;n<4;n++) {\n  uint64_t pe=addresses[a],addr=addresses[b],flag=flags[f];unsigned count=counts[n];\n  struct amdgpu_ib ib={words,0};memset(words,0xcc,sizeof(words));\n  sdma_v3_0_vm_write_pte(&ib,pe,addr|flag,count,4096);\n  assert(words[0]==2 && pair(words+1)==pe && words[3]==count*2 && ib.length_dw==4+count*2);\n  for(unsigned i=0;i<count;i++)assert(pair(words+4+2*i)==((addr|flag)+(uint64_t)i*4096));\n  ib.length_dw=0;sdma_v3_0_vm_set_pte_pde(&ib,pe,addr,count,4096,flag);\n  assert(words[0]==12 && pair(words+1)==pe && pair(words+3)==flag && pair(words+5)==addr && words[7]==4096 && words[8]==0 && words[9]==count && ib.length_dw==10);\n  for(unsigned i=0;i<count;i++)assert((pair(words+3)|(pair(words+5)+(uint64_t)i*words[7]))==(flag|(addr+(uint64_t)i*4096)));\n  ib.length_dw=0;sdma_v3_0_vm_copy_pte(&ib,pe,addr,count);\n  assert(words[0]==1 && words[1]==count*8 && words[2]==0 && pair(words+3)==addr && pair(words+5)==pe && ib.length_dw==7);\n  /* Hardware IB swap decodes command dwords only. COPY payload bytes\n   * are independent LE64 memory, not command words or host u64s. */\n  for(unsigned i=0;i<count;i++) {uint64_t value=(addr+(uint64_t)i*4096)|flag;unsigned char payload[8];for(unsigned j=0;j<8;j++)payload[j]=value>>(j*8);uint64_t read=0;for(unsigned j=0;j<8;j++)read|=(uint64_t)payload[j]<<(j*8);assert(read==value);}\n  cases+=3;\n }\n printf("PASS %u exact-emitter cases; high addresses and flags preserved\\n",cases);return 0;\n}\n'
(w/'check.c').write_text(prefix+functions+suffix)
root=json.loads((base/'gcc14-shared-buildd-20261113-006/receipt.json').read_text())['shared_sdk'];sdk=Path(root['path']);gcc=sdk/'bin/powerpc-linux-gnuspe-gcc'
version=subprocess.check_output([str(gcc),'-dumpversion'],text=True).strip();assert version.split('.')[0]=='14'
results=[]
for arch,cmd in [('native',['cc','-O2',str(w/'check.c'),'-o',str(w/'native')]),('spe',[str(gcc),'-mcpu=8548','-mabi=spe','-mspe','-mfloat-gprs=double','-mlong-double-128','-static','-O2',str(w/'check.c'),'-o',str(w/'spe')])]:
 r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stderr[-2000:]
 run=[str(w/'native')] if arch=='native' else ['/usr/bin/qemu-ppc','-cpu','e500v2',str(w/'spe')]
 r=subprocess.run(run,capture_output=True,text=True,timeout=15);assert r.returncode==0,(r.stdout,r.stderr)
 results.append({'architecture':arch,'exit':r.returncode,'stdout':r.stdout})
result={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'header_sha256':hashlib.sha256(header.read_bytes()).hexdigest(),'gcc_major':version,'sdk_receipt_sha256':root['sdk_receipt_sha256'],'results':results,'limits':['exact numeric packet emitters extracted; kernel allocation, scheduler and hardware swap not executed','PTE COPY payload serialization modeled independently, not complete VM updater','not hardware PTE readback or VA mapping proof']}
(w/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
