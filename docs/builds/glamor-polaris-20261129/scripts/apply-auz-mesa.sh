#!/bin/sh
# glamor fault: reconstruct auzieman's Mesa (Debian 25.0.7-2+deb13u1 with the Debian quilt series, then his
# candidate chain 0001-0014, polaris-be-20261113 0001-0006 and the four 2026-11-17 patches, all from
# review/derf-merge-20261123) in mesa-spe-work/src-mesa25-auz/mesa. Every patch must apply exactly
# (git apply, no fuzz); the first that does not stops the script.
set -e
W=/srv/data1/tabor-build/work/mesa-spe-work; P=$W/auz-mesa-patches; S=$W/src-mesa25-auz
rm -rf $S; mkdir -p $S
dpkg-source --no-check -x /srv/data1/tabor-build/work/e8/cache/mesa_25.0.7-2+deb13u1.dsc $S/mesa > $S/dpkg-source.log 2>&1
cd $S/mesa; git init -q; git add -A; git -c user.name=x -c user.email=x@x commit -qm debian
for p in $P/*.patch; do
  if git apply --check -p1 $p 2>/dev/null; then git apply -p1 $p; s=p1
  elif git apply --check -p2 $p 2>/dev/null; then git apply -p2 $p; s=p2
  else echo "FAIL $(basename $p)"; git apply --check -v -p1 $p 2>&1 | tail -5; exit 1; fi
  git add -A; git -c user.name=x -c user.email=x@x commit -qm "$(basename $p)"; echo "ok $s $(basename $p)"
done
git log --oneline | wc -l
