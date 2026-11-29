#!/bin/sh
# glamor fills, candidate fix for auzieman's Mesa: the threaded context uploads a user constant buffer
# itself (u_upload_data, a plain copy) and passes radeonsi a real buffer, so radeonsi's own conversion of
# user constant buffers to the GPU's little-endian order (si_upload_const_buffer, util_memcpy_cpu_to_le32)
# never runs: uniforms reach shaders byte-reversed (1.0f reads as a denormal, flushed to zero). On a
# big-endian host the threaded context now converts the same way. Builds on src-mesa25-auz-le (fix 0024):
# copies it to src-mesa25-auz-tc, applies the change (saved as auz-0025-tc-user-constants-le32.patch) and
# builds into mesa25-auz-tc-glx with build-mesa25-auz.sh's options.
set -e
W=/srv/data1/tabor-build/work/mesa-spe-work
rm -rf $W/src-mesa25-auz-tc; cp -a $W/src-mesa25-auz-le $W/src-mesa25-auz-tc; cd $W/src-mesa25-auz-tc/mesa
python3 - <<'PY'
from pathlib import Path
p = Path("src/gallium/auxiliary/util/u_threaded_context.c"); s = p.read_text()
old = """      buffer = NULL;
      u_upload_data(tc->base.const_uploader, 0, cb->buffer_size,
                    tc->ubo_alignment, cb->user_buffer, &offset, &buffer);
      u_upload_unmap(tc->base.const_uploader);
      take_ownership = true;"""
new = """      buffer = NULL;
#if UTIL_ARCH_BIG_ENDIAN
      /* The driver receives a real buffer, not the user buffer, so it cannot
       * convert the constants to the GPU's little-endian order as it does for
       * a user buffer it uploads itself (radeonsi: si_upload_const_buffer).
       * Convert them here the same way.
       */
      void *ptr = NULL;
      u_upload_alloc(tc->base.const_uploader, 0, cb->buffer_size,
                     tc->ubo_alignment, &offset, &buffer, &ptr);
      if (ptr)
         util_memcpy_cpu_to_le32(ptr, cb->user_buffer, cb->buffer_size);
#else
      u_upload_data(tc->base.const_uploader, 0, cb->buffer_size,
                    tc->ubo_alignment, cb->user_buffer, &offset, &buffer);
#endif
      u_upload_unmap(tc->base.const_uploader);
      take_ownership = true;"""
assert s.count(old) == 1
s = s.replace(old, new).replace('#include "util/u_memory.h"\n', '#include "util/u_memory.h"\n#include "util/u_math.h"\n#include "util/u_endian.h"\n', 1)
p.write_text(s)
PY
git diff > $W/auz-0025-tc-user-constants-le32.patch; git add -A; git -c user.name=x -c user.email=x@x commit -qm tc-const
sed -e 's|M=$W/mesa25-auz-glx|M=$W/mesa25-auz-tc-glx|' -e 's|/work/mesa25-auz-glx|/work/mesa25-auz-tc-glx|g' -e 's|--name mesa25-auz-glx|--name mesa25-auz-tc-glx|' \
    -e 's|src-mesa25-auz:/mesa-src|src-mesa25-auz-tc:/mesa-src|' -e 's|cp -a $W/mesa-spe-glx/stage $M/stage|cp -a $W/mesa25-auz-glx/stage $M/stage|' \
    $W/build-mesa25-auz.sh > $W/build-mesa25-auz-tc.sh
sh $W/build-mesa25-auz-tc.sh 2>&1 | grep -E "^==|libgallium|error|FAILED" | tail -8
