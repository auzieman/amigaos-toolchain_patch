#!/usr/bin/env python3
"""Write a source patch that treats powerpcspe like Debian's powerpc where Debian excludes powerpc.

Debian writes [!powerpc] for 32-bit big-endian PowerPC limits (little-endian-only
codecs such as LERC and LDAC, missing toolchains such as pandoc or a JDK).
powerpcspe is a separate architecture name, so those exclusions miss it and the
dependency becomes unsatisfiable. The same reasoning applies to e500v2, so:

  * debian/control: every [...] list containing !powerpc gains !powerpcspe;
  * debian/rules: only lines named by --rules-line (reviewed per source) gain
    powerpcspe after the word powerpc, keeping rules consistent with control.

Positive lists ([amd64 ... powerpc]) are left alone: they enable optional
features whose dependencies e500v2 does not have.

  make-powerpcspe-alias-patch.py --tree SRC --output PATCH [--rules-line REGEX ...]
"""
import argparse
import difflib
import re
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--tree', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--rules-line', action='append', default=[], help='regex selecting a reviewed debian/rules line')
a = p.parse_args()


def control(text):
    def fix(match):
        archs = match.group(1).split()
        if '!powerpc' in archs and '!powerpcspe' not in archs:
            archs.insert(archs.index('!powerpc') + 1, '!powerpcspe')
        return '[' + ' '.join(archs) + ']'
    return re.sub(r'\[([^\]\n]*)\]', fix, text)


def rules(text):
    out = []
    for line in text.splitlines(keepends=True):
        if any(re.search(x, line) for x in a.rules_line):
            fixed = re.sub(r'(?<![\w-])powerpc(?![\w-])', 'powerpc powerpcspe', line)
            assert fixed != line, 'Reviewed rules line has no powerpc word: ' + line
            line = fixed
        out.append(line)
    return ''.join(out)


patch = []
for name, transform in [('debian/control', control), ('debian/rules', rules)]:
    old = (a.tree / name).read_text()
    new = transform(old)
    patch += difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                  'a/' + name, 'b/' + name)
assert patch, 'No powerpc exclusion to extend'
a.output.write_text(''.join(patch))
