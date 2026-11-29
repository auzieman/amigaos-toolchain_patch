#!/bin/sh
# glamor fault (board side): choose which Mesa the /e8 chroot's Xorg loads from /opt/a1222-gl-spe3/lib
# (Xorg's rpath and LD_LIBRARY_PATH). Usage: e8x-mesa-swap.sh 262|250|251|252
#   262  linux-be Mesa 26.2.3 with GLX, as staged by e8x-stage.sh + mesa-glx-overlay.tar
#   250  auzieman's Mesa 25.0.7 (lib.250 from mesa25-auz-overlay.tar) over the same non-Mesa libraries
#   251  the same plus the candidate fix: LE IB publication follows polaris11_le_user_ib (lib.251)
#   252  251 plus the threaded-context user-constant fix (lib.252: Mesa files only; libelf and
#        its libraries come from lib.250)
# The first call saves the staged tree as lib.262. Mesa's own files are removed before 25.0.7 goes in,
# so nothing from 26.2.3 (libgallium, dri/, gbm/) can be picked up by the 25.0.7 loaders.
set -e; O=/e8/opt/a1222-gl-spe3
pgrep -x Xorg > /dev/null && { echo "Xorg running; stop it first"; exit 1; }
[ -d $O/lib.262 ] || cp -a $O/lib $O/lib.262
rm -rf $O/lib; cp -a $O/lib.262 $O/lib
if [ "$1" = 250 ] || [ "$1" = 251 ] || [ "$1" = 252 ]; then
  cd $O/lib; rm -rf dri gbm libgallium-* libGL.so* libEGL.so* libGLESv2.so* libgbm.so* libglapi.so*
  cp -a $O/lib.250/. $O/lib/; cp -a $O/lib.$1/. $O/lib/
fi
ls $O/lib | grep -E "^libgallium"; ls $O/lib/dri | tr '\n' ' '; echo
