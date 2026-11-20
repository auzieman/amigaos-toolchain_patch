from pathlib import Path
import json,subprocess,hashlib
b=Path('/srv/data1/tabor-build/linux-live-001/work');w=b/'compute-le-contract-20261113-001';w.mkdir(exist_ok=False)
m=(b/'mesa-compute-le-20261113-001/mesa-source/src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp').read_text();k=(b/'e2e-usb-20261113-016/source/drivers/gpu/drm/amd/amdgpu/amdgpu_cs.c').read_text()
a=m.index('static bool tabor_explicit_le_gfx_ib');z=m.index('/* Default-off CPU-only',a);helpers=m[a:z]
a=k.index('#ifdef __BIG_ENDIAN',k.index('ib->flags = chunk_ib->flags;'));z=k.index('#endif',a)+len('#endif');predicate=k[a:z]
prefix="""typedef unsigned int uint32_t; typedef _Bool bool;
#define true 1
#define false 0
#define UTIL_ARCH_BIG_ENDIAN 1
#define __BIG_ENDIAN 1
#define AMD_IP_GFX 0
#define AMD_IP_COMPUTE 1
#define AMDGPU_RING_TYPE_GFX 0
#define AMDGPU_RING_TYPE_COMPUTE 1
#define CHIP_POLARIS11 1
#define fprintf(...) 0
enum amd_ip_type { ip0, ip1, ip2, ip3 };
struct amdgpu_winsys { struct {int family;} info; };
static bool option;
static bool debug_get_bool_option(const char *s, bool d) { return option; }
static uint32_t util_cpu_to_le32(uint32_t x) { return __builtin_bswap32(x); }
struct adev { int asic_type; }; struct parser {struct adev *adev;};
struct funcs {int type;}; struct ring {struct funcs *funcs;}; struct ib {bool is_le;};
static bool amdgpu_polaris11_le_user_ib;
"""
fn='static bool kernel_contract(int family,int engine) { struct adev d={family}; struct parser pp={&d}; struct parser *p=&pp; struct funcs f={engine}; struct ring rr={&f}; struct ring *ring=&rr; struct ib ii={0}; struct ib *ib=&ii;\n'+predicate+'\nreturn ib->is_le;}\n'
main="""static int check(void) {
for(int fam=0;fam<2;fam++) for(int eng=0;eng<4;eng++) for(int opt=0;opt<2;opt++) {
 struct amdgpu_winsys aws={{fam}}; option=amdgpu_polaris11_le_user_ib=opt;
 bool ml=tabor_explicit_le_gfx_ib(&aws,(enum amd_ip_type)eng);
 bool kl=kernel_contract(fam,eng);
 bool expected=fam && opt && eng<2;
 if(ml!=expected || kl!=expected) return 1;
 uint32_t words[4]={0xc0055000u,0x12345678u,0x00000001u,0xdeadbeefu};
 if(ml) {
  tabor_serialize_gfx_ib(words,4);
  unsigned char *bytes=(unsigned char *)words;
  if(bytes[0]!=0x00 || bytes[1]!=0x50 || bytes[2]!=0x05 || bytes[3]!=0xc0) return 2;
  if(bytes[4]!=0x78 || bytes[5]!=0x56 || bytes[6]!=0x34 || bytes[7]!=0x12) return 3;
 }
} return 0; }
void _start(void) {int r=check(); __asm__ volatile("mr 3,%0; li 0,1; sc"::"r"(r):"r0","r3","memory"); __builtin_unreachable(); }
"""
s=prefix+helpers+fn+main;(w/'check.c').write_text(s)
r=json.loads((b/'gcc14-shared-buildd-20261113-006/receipt.json').read_text())['shared_sdk'];sdk=Path(r['path']);cc=str(sdk/'bin/powerpc-linux-gnuspe-gcc');version=subprocess.check_output([cc,'-dumpfullversion'],text=True).strip();assert version.startswith('14.')
cmd=[cc,'-O2','-mcpu=8548','-mabi=spe','-mspe','-mfloat-gprs=double','-mlong-double-128','-nostdlib','-static','-no-pie','-fno-stack-protector','-fno-builtin','-Wl,-e,_start',str(w/'check.c'),'-o',str(w/'check')]
p=subprocess.run(cmd,capture_output=True,text=True);(w/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
p=subprocess.run(['/usr/bin/qemu-ppc','-cpu','e500v2',str(w/'check')],capture_output=True,text=True,timeout=10);assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
out={'status':'passed','gcc':version,'predicate_cases':16,'actual_ppc32_be_store_bytes_checked':True,'source_sha256':hashlib.sha256(s.encode()).hexdigest(),'kernel_016_paired':True,'gpu_execution_tested':False,'limits':'Extracted exact predicates/serialization, not hardware fetch or queue execution.'};(w/'result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
