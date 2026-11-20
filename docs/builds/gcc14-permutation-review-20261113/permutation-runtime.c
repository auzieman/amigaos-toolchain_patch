typedef unsigned int V __attribute__((vector_size(8)));
typedef union { V v; unsigned int x[2]; } U;
__attribute__((noinline,noclone)) V p_mm00(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,0,0); }
__attribute__((noinline,noclone)) V p_mm01(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,0,1); }
__attribute__((noinline,noclone)) V p_mm02(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,0,2); }
__attribute__((noinline,noclone)) V p_mm03(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,0,3); }
__attribute__((noinline,noclone)) V p_mm10(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,1,0); }
__attribute__((noinline,noclone)) V p_mm11(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,1,1); }
__attribute__((noinline,noclone)) V p_mm12(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,1,2); }
__attribute__((noinline,noclone)) V p_mm13(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,1,3); }
__attribute__((noinline,noclone)) V p_mm20(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,2,0); }
__attribute__((noinline,noclone)) V p_mm21(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,2,1); }
__attribute__((noinline,noclone)) V p_mm22(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,2,2); }
__attribute__((noinline,noclone)) V p_mm23(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,2,3); }
__attribute__((noinline,noclone)) V p_mm30(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,3,0); }
__attribute__((noinline,noclone)) V p_mm31(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,3,1); }
__attribute__((noinline,noclone)) V p_mm32(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,3,2); }
__attribute__((noinline,noclone)) V p_mm33(const V *a,const V *b) { return __builtin_shufflevector(*a,*b,3,3); }
__attribute__((noinline,noclone)) V p_mr00(const V *a,V b) { return __builtin_shufflevector(*a,b,0,0); }
__attribute__((noinline,noclone)) V p_mr01(const V *a,V b) { return __builtin_shufflevector(*a,b,0,1); }
__attribute__((noinline,noclone)) V p_mr02(const V *a,V b) { return __builtin_shufflevector(*a,b,0,2); }
__attribute__((noinline,noclone)) V p_mr03(const V *a,V b) { return __builtin_shufflevector(*a,b,0,3); }
__attribute__((noinline,noclone)) V p_mr10(const V *a,V b) { return __builtin_shufflevector(*a,b,1,0); }
__attribute__((noinline,noclone)) V p_mr11(const V *a,V b) { return __builtin_shufflevector(*a,b,1,1); }
__attribute__((noinline,noclone)) V p_mr12(const V *a,V b) { return __builtin_shufflevector(*a,b,1,2); }
__attribute__((noinline,noclone)) V p_mr13(const V *a,V b) { return __builtin_shufflevector(*a,b,1,3); }
__attribute__((noinline,noclone)) V p_mr20(const V *a,V b) { return __builtin_shufflevector(*a,b,2,0); }
__attribute__((noinline,noclone)) V p_mr21(const V *a,V b) { return __builtin_shufflevector(*a,b,2,1); }
__attribute__((noinline,noclone)) V p_mr22(const V *a,V b) { return __builtin_shufflevector(*a,b,2,2); }
__attribute__((noinline,noclone)) V p_mr23(const V *a,V b) { return __builtin_shufflevector(*a,b,2,3); }
__attribute__((noinline,noclone)) V p_mr30(const V *a,V b) { return __builtin_shufflevector(*a,b,3,0); }
__attribute__((noinline,noclone)) V p_mr31(const V *a,V b) { return __builtin_shufflevector(*a,b,3,1); }
__attribute__((noinline,noclone)) V p_mr32(const V *a,V b) { return __builtin_shufflevector(*a,b,3,2); }
__attribute__((noinline,noclone)) V p_mr33(const V *a,V b) { return __builtin_shufflevector(*a,b,3,3); }
__attribute__((noinline,noclone)) V p_rm00(V a,const V *b) { return __builtin_shufflevector(a,*b,0,0); }
__attribute__((noinline,noclone)) V p_rm01(V a,const V *b) { return __builtin_shufflevector(a,*b,0,1); }
__attribute__((noinline,noclone)) V p_rm02(V a,const V *b) { return __builtin_shufflevector(a,*b,0,2); }
__attribute__((noinline,noclone)) V p_rm03(V a,const V *b) { return __builtin_shufflevector(a,*b,0,3); }
__attribute__((noinline,noclone)) V p_rm10(V a,const V *b) { return __builtin_shufflevector(a,*b,1,0); }
__attribute__((noinline,noclone)) V p_rm11(V a,const V *b) { return __builtin_shufflevector(a,*b,1,1); }
__attribute__((noinline,noclone)) V p_rm12(V a,const V *b) { return __builtin_shufflevector(a,*b,1,2); }
__attribute__((noinline,noclone)) V p_rm13(V a,const V *b) { return __builtin_shufflevector(a,*b,1,3); }
__attribute__((noinline,noclone)) V p_rm20(V a,const V *b) { return __builtin_shufflevector(a,*b,2,0); }
__attribute__((noinline,noclone)) V p_rm21(V a,const V *b) { return __builtin_shufflevector(a,*b,2,1); }
__attribute__((noinline,noclone)) V p_rm22(V a,const V *b) { return __builtin_shufflevector(a,*b,2,2); }
__attribute__((noinline,noclone)) V p_rm23(V a,const V *b) { return __builtin_shufflevector(a,*b,2,3); }
__attribute__((noinline,noclone)) V p_rm30(V a,const V *b) { return __builtin_shufflevector(a,*b,3,0); }
__attribute__((noinline,noclone)) V p_rm31(V a,const V *b) { return __builtin_shufflevector(a,*b,3,1); }
__attribute__((noinline,noclone)) V p_rm32(V a,const V *b) { return __builtin_shufflevector(a,*b,3,2); }
__attribute__((noinline,noclone)) V p_rm33(V a,const V *b) { return __builtin_shufflevector(a,*b,3,3); }
__attribute__((noinline,noclone)) V p_rr00(V a,V b) { return __builtin_shufflevector(a,b,0,0); }
__attribute__((noinline,noclone)) V p_rr01(V a,V b) { return __builtin_shufflevector(a,b,0,1); }
__attribute__((noinline,noclone)) V p_rr02(V a,V b) { return __builtin_shufflevector(a,b,0,2); }
__attribute__((noinline,noclone)) V p_rr03(V a,V b) { return __builtin_shufflevector(a,b,0,3); }
__attribute__((noinline,noclone)) V p_rr10(V a,V b) { return __builtin_shufflevector(a,b,1,0); }
__attribute__((noinline,noclone)) V p_rr11(V a,V b) { return __builtin_shufflevector(a,b,1,1); }
__attribute__((noinline,noclone)) V p_rr12(V a,V b) { return __builtin_shufflevector(a,b,1,2); }
__attribute__((noinline,noclone)) V p_rr13(V a,V b) { return __builtin_shufflevector(a,b,1,3); }
__attribute__((noinline,noclone)) V p_rr20(V a,V b) { return __builtin_shufflevector(a,b,2,0); }
__attribute__((noinline,noclone)) V p_rr21(V a,V b) { return __builtin_shufflevector(a,b,2,1); }
__attribute__((noinline,noclone)) V p_rr22(V a,V b) { return __builtin_shufflevector(a,b,2,2); }
__attribute__((noinline,noclone)) V p_rr23(V a,V b) { return __builtin_shufflevector(a,b,2,3); }
__attribute__((noinline,noclone)) V p_rr30(V a,V b) { return __builtin_shufflevector(a,b,3,0); }
__attribute__((noinline,noclone)) V p_rr31(V a,V b) { return __builtin_shufflevector(a,b,3,1); }
__attribute__((noinline,noclone)) V p_rr32(V a,V b) { return __builtin_shufflevector(a,b,3,2); }
__attribute__((noinline,noclone)) V p_rr33(V a,V b) { return __builtin_shufflevector(a,b,3,3); }
void _start(void) { U a={.x={0x11223344U,0x55667788U}}, b={.x={0x99aabbccU,0xddeeff00U}}, r; unsigned int x[4]={0x11223344U,0x55667788U,0x99aabbccU,0xddeeff00U}; unsigned int failed=0;
r.v=p_mm00(&a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[0]) ++failed;
r.v=p_mm01(&a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[1]) ++failed;
r.v=p_mm02(&a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[2]) ++failed;
r.v=p_mm03(&a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[3]) ++failed;
r.v=p_mm10(&a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[0]) ++failed;
r.v=p_mm11(&a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[1]) ++failed;
r.v=p_mm12(&a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[2]) ++failed;
r.v=p_mm13(&a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[3]) ++failed;
r.v=p_mm20(&a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[0]) ++failed;
r.v=p_mm21(&a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[1]) ++failed;
r.v=p_mm22(&a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[2]) ++failed;
r.v=p_mm23(&a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[3]) ++failed;
r.v=p_mm30(&a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[0]) ++failed;
r.v=p_mm31(&a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[1]) ++failed;
r.v=p_mm32(&a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[2]) ++failed;
r.v=p_mm33(&a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[3]) ++failed;
r.v=p_mr00(&a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[0]) ++failed;
r.v=p_mr01(&a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[1]) ++failed;
r.v=p_mr02(&a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[2]) ++failed;
r.v=p_mr03(&a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[3]) ++failed;
r.v=p_mr10(&a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[0]) ++failed;
r.v=p_mr11(&a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[1]) ++failed;
r.v=p_mr12(&a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[2]) ++failed;
r.v=p_mr13(&a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[3]) ++failed;
r.v=p_mr20(&a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[0]) ++failed;
r.v=p_mr21(&a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[1]) ++failed;
r.v=p_mr22(&a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[2]) ++failed;
r.v=p_mr23(&a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[3]) ++failed;
r.v=p_mr30(&a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[0]) ++failed;
r.v=p_mr31(&a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[1]) ++failed;
r.v=p_mr32(&a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[2]) ++failed;
r.v=p_mr33(&a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[3]) ++failed;
r.v=p_rm00(a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[0]) ++failed;
r.v=p_rm01(a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[1]) ++failed;
r.v=p_rm02(a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[2]) ++failed;
r.v=p_rm03(a.v,&b.v); if(r.x[0]!=x[0] || r.x[1]!=x[3]) ++failed;
r.v=p_rm10(a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[0]) ++failed;
r.v=p_rm11(a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[1]) ++failed;
r.v=p_rm12(a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[2]) ++failed;
r.v=p_rm13(a.v,&b.v); if(r.x[0]!=x[1] || r.x[1]!=x[3]) ++failed;
r.v=p_rm20(a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[0]) ++failed;
r.v=p_rm21(a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[1]) ++failed;
r.v=p_rm22(a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[2]) ++failed;
r.v=p_rm23(a.v,&b.v); if(r.x[0]!=x[2] || r.x[1]!=x[3]) ++failed;
r.v=p_rm30(a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[0]) ++failed;
r.v=p_rm31(a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[1]) ++failed;
r.v=p_rm32(a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[2]) ++failed;
r.v=p_rm33(a.v,&b.v); if(r.x[0]!=x[3] || r.x[1]!=x[3]) ++failed;
r.v=p_rr00(a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[0]) ++failed;
r.v=p_rr01(a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[1]) ++failed;
r.v=p_rr02(a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[2]) ++failed;
r.v=p_rr03(a.v,b.v); if(r.x[0]!=x[0] || r.x[1]!=x[3]) ++failed;
r.v=p_rr10(a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[0]) ++failed;
r.v=p_rr11(a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[1]) ++failed;
r.v=p_rr12(a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[2]) ++failed;
r.v=p_rr13(a.v,b.v); if(r.x[0]!=x[1] || r.x[1]!=x[3]) ++failed;
r.v=p_rr20(a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[0]) ++failed;
r.v=p_rr21(a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[1]) ++failed;
r.v=p_rr22(a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[2]) ++failed;
r.v=p_rr23(a.v,b.v); if(r.x[0]!=x[2] || r.x[1]!=x[3]) ++failed;
r.v=p_rr30(a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[0]) ++failed;
r.v=p_rr31(a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[1]) ++failed;
r.v=p_rr32(a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[2]) ++failed;
r.v=p_rr33(a.v,b.v); if(r.x[0]!=x[3] || r.x[1]!=x[3]) ++failed;
register unsigned long status __asm__("r3")=failed; __asm__ volatile("li 0,1; sc" : "+r"(status) : : "r0", "memory"); __builtin_unreachable(); }
