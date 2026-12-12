#!/bin/sh
# Cross builds compile .go with the build machine guile (guile-3.0:native), whose own system/vm/assembler.go
# byte-swaps .rtl-text before patch-relocs! (native-endian writes): cross-endian .go get little-endian branch and
# text-label offsets. tabor-0002 fixes the source tree, but the host compiler does the compiling, so apply the
# same reorder to the installed host assembler and recompile it. Idempotent.
set -e
S=/usr/share/guile/3.0/system/vm/assembler.scm
G=$(ls /usr/lib/*/guile/3.0/ccache/system/vm/assembler.go | head -1)
grep -q "patch while the buffer is still in host order" $S && exit 0
perl -0pi -e "s/\(unless \(eq\? \(asm-endianness asm\) \(native-endianness\)\)\n(\s+)\(byte-swap\/4! buf\)\)\n(\s+)\(patch-relocs! buf \(asm-relocs asm\) \(asm-labels asm\)\)\)/;; patch while the buffer is still in host order, then swap\n\$2(patch-relocs! buf (asm-relocs asm) (asm-labels asm))\n\$2(unless (eq? (asm-endianness asm) (native-endianness))\n\$1(byte-swap\/4! buf)))/" $S
grep -q "patch while the buffer is still in host order" $S
guile-3.0 --no-auto-compile -c "(use-modules (system base compile)) (compile-file \"$S\" #:output-file \"$G\")" >/dev/null
echo "guile host assembler patched and recompiled: $G"
