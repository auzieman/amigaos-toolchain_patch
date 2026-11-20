/* SPDX-License-Identifier: MIT
 * PPC32 integer-only bounded wireframe cube. No GPU commands or modesetting.
 */
#include <linux/fb.h>
#include <asm/unistd.h>
#include <asm/fcntl.h>
typedef unsigned int u32;
static unsigned char counts[128*96];
static unsigned char row[16384] __attribute__((aligned(4)));
static unsigned char verify[16384] __attribute__((aligned(4)));
static struct fb_var_screeninfo var;
static struct fb_fix_screeninfo fix;
struct saved { u32 magic, xres, yres, stride, bpp, x, y, width, height; };

__attribute__((noinline)) static long sys3(long n,long a,long b,long c) {
 register long r0 __asm__("r0")=n,r3 __asm__("r3")=a;
 register long r4 __asm__("r4")=b,r5 __asm__("r5")=c;
 unsigned long cr;
 __asm__ volatile("sc\n\tmfcr %0":"=&r"(cr),"+r"(r0),"+r"(r3),"+r"(r4),"+r"(r5)
  ::"r6","r7","r8","r9","r10","r11","r12","ctr","cr0","memory");
 return cr&0x10000000u ? -r3 : r3;
}
static u32 length(const char *s){u32 n=0;while(s[n])n++;return n;}
static void text(const char *s){sys3(__NR_write,1,(long)s,length(s));}
static void number(u32 n){char s[12];u32 i=11;s[i]=0;do{s[--i]='0'+n%10;n/=10;}while(n);text(s+i);}
static int equal(const char *a,const char *b){while(*a&&*a==*b)a++,b++;return *a==*b;}
static int transfer(int fd,void *data,u32 size,int writing){
 unsigned char *p=data;while(size){long n=sys3(writing?__NR_write:__NR_read,fd,(long)p,size);
  if(n<=0)return 0;
  p+=n;size-=n;
 }return 1;
}
static int seek(int fd,u32 offset){return sys3(__NR_lseek,fd,offset,0)==(long)offset;}
static int failure(const char *where){text("FB_CUBE_FAIL ");text(where);text("\n");return 1;}
static u32 channel(u32 c,struct fb_bitfield field){return ((c*((1u<<field.length)-1)+127)/255)<<field.offset;}
static u32 pixel(u32 n){
 if(n==96)return 0;
 return channel(n*13%256,var.red)|channel(n*7%256,var.green)|channel(n*19%256,var.blue);
}

static u32 canvas[320*320], original[320*320];
static const int sine[64]={0,100,200,297,392,483,569,650,724,792,851,903,946,980,1004,1019,1024,1019,1004,980,946,903,851,792,724,650,569,483,392,297,200,100,0,-100,-200,-297,-392,-483,-569,-650,-724,-792,-851,-903,-946,-980,-1004,-1019,-1024,-1019,-1004,-980,-946,-903,-851,-792,-724,-650,-569,-483,-392,-297,-200,-100};
static void line(int x,int y,int xx,int yy,u32 c){
 int dx=xx>x?xx-x:x-xx,sx=x<xx?1:-1,dy=yy>y?y-yy:yy-y,sy=y<yy?1:-1,e=dx+dy;
 for(int n=0;n<640;n++){if(x>=0&&x<320&&y>=0&&y<320)canvas[y*320+x]=c;
 if(x==xx&&y==yy)break;int ee=2*e;if(ee>=dy){e+=dy;x+=sx;}if(ee<=dx){e+=dx;y+=sy;}}
}
static int region(int fb,u32 *data,u32 x,u32 y,int writing){
 for(u32 r=0;r<320;r++)if(!seek(fb,(y+r)*fix.line_length+x*4)||!transfer(fb,data+r*320,1280,writing))return 0;
 return 1;
}
__attribute__((used)) static int app(int argc,char **argv){
 int fixture=argc==4&&equal(argv[1],"--fixture");
 if(!fixture && (argc!=3||!equal(argv[1],"--animate")))return failure("usage --animate backup or --fixture file backup");
 int fb=sys3(__NR_open,(long)(fixture?argv[2]:"/dev/fb0"),O_RDWR,0);if(fb<0)return failure("open");
 if(fixture){var.xres=1920;var.yres=1080;var.bits_per_pixel=32;var.red.offset=16;var.red.length=8;var.green.offset=8;var.green.length=8;var.blue.length=8;fix.line_length=7680;fix.smem_len=8294400;fix.visual=FB_VISUAL_TRUECOLOR;}
 else if(sys3(__NR_ioctl,fb,FBIOGET_VSCREENINFO,(long)&var)<0||sys3(__NR_ioctl,fb,FBIOGET_FSCREENINFO,(long)&fix)<0)return failure("geometry");
 if(var.xres<1024||var.yres<768||var.xres>4096||var.yres>4096||var.bits_per_pixel!=32||fix.visual!=FB_VISUAL_TRUECOLOR||var.xoffset||var.yoffset||fix.line_length<var.xres*4||fix.line_length>16384||fix.smem_len<fix.line_length*var.yres)return failure("unsupported geometry");
 struct fb_bitfield fs[3]={var.red,var.green,var.blue};u32 mask=0;
 for(int i=0;i<3;i++){if(fs[i].length!=8||fs[i].offset>24||fs[i].msb_right||(mask&(255u<<fs[i].offset)))return failure("channels");mask|=255u<<fs[i].offset;}
 u32 x=var.xres-336,y=(var.yres-320)/2;
 if(!region(fb,original,x,y,0))return failure("read original");
 struct saved h={0x43554231,var.xres,var.yres,fix.line_length,32,x,y,320,320};
 int backup=sys3(__NR_open,(long)argv[fixture?3:2],O_WRONLY|O_CREAT|O_EXCL,0600);
 if(backup<0||!transfer(backup,&h,sizeof h,1)||!transfer(backup,original,sizeof original,1))return failure("backup before drawing");
 sys3(__NR_close,backup,0,0);
 int ok=1;u32 cyan=channel(80,var.red)|channel(220,var.green)|channel(255,var.blue);
 u32 orange=channel(255,var.red)|channel(130,var.green)|channel(50,var.blue);
 for(int frame=0;frame<(fixture?64:240);frame++){
  for(u32 i=0;i<320*320;i++)canvas[i]=0;
  int pts[8][2],s=sine[frame%64],c=sine[(frame+16)%64],ss=sine[(frame/2)%64],cc=sine[(frame/2+16)%64];
  for(int i=0;i<8;i++){int a=(i&1)?90:-90,b=(i&2)?90:-90,d=(i&4)?90:-90;
   int rx=(a*c+d*s)/1024,rz=(d*c-a*s)/1024,ry=(b*cc-rz*ss)/1024;rz=(b*ss+rz*cc)/1024;
   pts[i][0]=160+rx*350/(rz+512);pts[i][1]=160+ry*350/(rz+512);}
  for(int i=0;i<8;i++)for(int bit=1;bit<=4;bit*=2)if(!(i&bit))line(pts[i][0],pts[i][1],pts[i|bit][0],pts[i|bit][1],bit==4?orange:cyan);
  if(!region(fb,canvas,x,y,1)){ok=0;break;}
  if(frame==0){for(u32 r=0;r<320;r++){if(!seek(fb,(y+r)*fix.line_length+x*4)||!transfer(fb,verify,1280,0)){ok=0;break;}for(u32 b=0;b<1280;b++)if(verify[b]!=((unsigned char*)(canvas+r*320))[b])ok=0;}}
  if(!ok)break;
  if(!fixture){long delay[2]={0,100000000};sys3(__NR_nanosleep,(long)delay,0,0);}
 }
 int restored=region(fb,original,x,y,1);sys3(__NR_close,fb,0,0);
 if(!ok||!restored)return failure("draw/readback/restore; backup retained");
 text("FB_CUBE_PASS frames=");number(fixture?64:240);text(" readback=PASS restored=YES cpu_only=YES\n");return 0;
}
__asm__(".text\n.globl _start\n_start:\nlwz 3,0(1)\naddi 4,1,4\nbl app\nli 0,1\nsc\n1: b 1b\n");
