#!/bin/sh
# glamor fault, candidate fix for auzieman's Mesa: TABOR_POLARIS11_LE_IB defaults to the kernel's
# polaris11_le_user_ib parameter instead of off, so Mesa's IB byte order follows what the kernel will
# fetch unless the variable overrides it. Copies src-mesa25-auz to src-mesa25-auz-le, applies the change
# (written as a patch, saved as auz-0024-le-ib-follows-kernel-parameter.patch), and builds it with
# build-mesa25-auz.sh's options into mesa25-auz-le-glx.
set -e
W=/srv/data1/tabor-build/work/mesa-spe-work
rm -rf $W/src-mesa25-auz-le; cp -a $W/src-mesa25-auz $W/src-mesa25-auz-le; cd $W/src-mesa25-auz-le/mesa
python3 - <<'PY'
from pathlib import Path
p = Path("src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp"); s = p.read_text()
old = '          debug_get_bool_option("TABOR_POLARIS11_LE_IB", false);'
new = '          debug_get_bool_option("TABOR_POLARIS11_LE_IB", tabor_kernel_le_user_ib());'
helper = '''#if UTIL_ARCH_BIG_ENDIAN
/* The kernel fetches user IBs little-endian when amdgpu is loaded with
 * polaris11_le_user_ib=1. Follow that by default, so a process that does not
 * set TABOR_POLARIS11_LE_IB still publishes IBs in the order the kernel reads.
 */
static bool tabor_kernel_le_user_ib(void)
{
   static int cached = -1;
   if (cached < 0) {
      FILE *f = fopen("/sys/module/amdgpu/parameters/polaris11_le_user_ib", "r");
      int c = f ? fgetc(f) : EOF;
      if (f)
         fclose(f);
      cached = c == 'Y' || c == '1';
   }
   return cached;
}
#endif

'''
assert s.count(old) == 1
i = s.rfind("static", 0, s.index(old))
s = s.replace(old, new)
s = s[:i] + helper + s[i:]
p.write_text(s)
PY
git diff > $W/auz-0024-le-ib-follows-kernel-parameter.patch; git add -A; git -c user.name=x -c user.email=x@x commit -qm le-default
grep -n -B2 -A22 "^static bool tabor_kernel_le_user_ib" src/gallium/winsys/amdgpu/drm/amdgpu_cs.cpp | head -40
sed -e 's|M=$W/mesa25-auz-glx|M=$W/mesa25-auz-le-glx|' -e 's|/work/mesa25-auz-glx|/work/mesa25-auz-le-glx|g' -e 's|--name mesa25-auz-glx|--name mesa25-auz-le-glx|' \
    -e 's|src-mesa25-auz:/mesa-src|src-mesa25-auz-le:/mesa-src|' -e 's|cp -a $W/mesa-spe-glx/stage $M/stage|cp -a $W/mesa25-auz-glx/stage $M/stage|' \
    $W/build-mesa25-auz.sh > $W/build-mesa25-auz-le.sh
grep -c "auz-le" $W/build-mesa25-auz-le.sh; sh $W/build-mesa25-auz-le.sh 2>&1 | grep -E "^==|libgallium|error|FAILED" | tail -8
