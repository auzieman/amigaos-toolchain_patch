from pathlib import Path
import difflib,json,hashlib,subprocess
b=Path('/srv/data1/tabor-build/linux-live-001/work');w=b/'mesa-chain-endian-review-20261113-002';w.mkdir(exist_ok=False)
p=b/'f2f-contract-20261109-001/mesa-source/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp';s=p.read_text()
old='   radeon_emit(rcs, va);\n   radeon_emit(rcs, va >> 32);'
new='   /* Chained fetch must use the same encoding as the completed stream.\n    * Kernel native-BE IB fetch sets endian=2; explicit-LE streams use0.\n    */\n   uint32_t ib_base_lo = va;\n#if UTIL_ARCH_BIG_ENDIAN\n   if ((cs->ip_type == AMD_IP_GFX || cs->ip_type == AMD_IP_COMPUTE) &&\n       !tabor_explicit_le_gfx_ib(cs->aws, cs->ip_type))\n      ib_base_lo |= 2;\n#endif\n   radeon_emit(rcs, ib_base_lo);\n   radeon_emit(rcs, va >> 32);'
assert s.count(old)==1
updated=s.replace(old,new)
(w/'fix-native-be-chained-ib-fetch.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),updated.splitlines(True),fromfile='a/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp',tofile='b/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp')))
# Model the fetch-endian decision against the kernel's first-level contract.
# This does not execute Mesa's whole chain writer or a GPU.
test='#include <stdint.h>\n#include <stdio.h>\n#include <assert.h>\nint main(void) {\n uint64_t addr[]={0x1000ull,0x12345000ull,0x312345000ull};unsigned cases=0,old_bad=0;\n for(unsigned be=0;be<2;be++)for(unsigned le=0;le<2;le++)for(unsigned i=0;i<3;i++) {\n  uint32_t low=addr[i];if(be&&!le)low|=2;\n  uint32_t expected=(uint32_t)addr[i]|((be&&!le)?2:0);\n  assert(low==expected);assert((((uint64_t)(uint32_t)(addr[i]>>32)<<32)|(low&~3u))==addr[i]);\n  old_bad+=((uint32_t)addr[i]!=expected);cases++;\n }\n assert(old_bad==3);printf("PASS %u contract cases; legacy mismatch cases=%u\\n",cases,old_bad);return 0;\n}\n'
(w/'check.c').write_text(test)
sdk=Path(json.loads((b/'gcc14-shared-buildd-20261113-006/receipt.json').read_text())['shared_sdk']['path'])
results=[]
for name,cmd in [('native',['cc','-O2',str(w/'check.c'),'-o',str(w/'native')]),('spe',[str(sdk/'bin/powerpc-linux-gnuspe-gcc'),'-static','-O2','-mcpu=8548','-mabi=spe','-mspe','-mfloat-gprs=double','-mlong-double-128',str(w/'check.c'),'-o',str(w/'spe')])]:
 p=subprocess.run(cmd,capture_output=True,text=True);assert p.returncode==0,p.stderr
 p=subprocess.run([str(w/'native')] if name=='native' else ['qemu-ppc','-cpu','e500v2',str(w/'spe')],capture_output=True,text=True,timeout=10);assert p.returncode==0
 results.append({'arch':name,'exit':p.returncode,'stdout':p.stdout})
(w/'result.json').write_text(json.dumps({'source_sha256':hashlib.sha256(s.encode()).hexdigest(),'results':results,'limits':'decision model only; not full Mesa build, hardware, or explanation of single-chunk explicit-LE gfx failure','deployed':False},indent=2)+'\n');print(json.dumps(results))
