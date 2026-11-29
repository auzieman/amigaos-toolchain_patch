#!/bin/sh
# glamor fault, auzieman's Mesa matrix (board side, fresh boot, after e8x-stage.sh and the three Mesa
# overlays). Each case: select a Mesa with e8x-mesa-swap.sh, start Xorg (modesetting + glamor) with the
# case's environment, print the libgallium Xorg mapped, run x8-redirect (24 pixel checks: solid fills and
# PutImage, window and pixmap, depth 24 and 32), stop Xorg. Cases expected clean run first; the one
# expected to fault (his Mesa, no variables) runs last. The kernel log is captured for the whole run
# raw from /dev/kmsg (busybox dmesg cannot follow; the ring buffer overflows with PWR_TRACE) into
# /e8/tmp/am/kmsg.raw, and filtered at the end, so a ring timeout and reset after a fault stay in it.
#   1 250 LE_IB=1 NATIVE_VERTEX=1  his Mesa, both opt-ins: do glamor fills pass?
#   2 251 (none)                   candidate fix: IB order follows the kernel parameter, no variables
#   3 251 NATIVE_VERTEX=1          candidate fix plus native vertex data
#   4 250 (none)                   his Mesa as his start script runs it: fault expected
lsmod | grep -q '^amdgpu' || modprobe amdgpu polaris11_le_user_ib=1
sleep 3; echo "polaris11_le_user_ib=$(cat /sys/module/amdgpu/parameters/polaris11_le_user_ib) $(uname -r)"
A=/e8/tmp/am; mkdir -p $A; dmesg -c > /dev/null
cat /dev/kmsg > $A/kmsg.raw & K=$!
km() { grep -v PWR_TRACE $A/kmsg.raw | cut -d';' -f2-; }
run() { n=$1; lib=$2; shift 2
  echo "=== case $n: Mesa $lib, env: ${*:-(none)}"
  sh /tmp/e8x-mesa-swap.sh $lib | head -1
  rm -f /e8/tmp/.X0-lock /e8/tmp/.X11-unix/X0; export XENV="$*" N=$n
  chroot /e8 /bin/sh -c 'export LD_LIBRARY_PATH=/opt/a1222-gl-spe3/lib HOME=/tmp; mkdir -p /tmp/am
env $XENV Xorg :0 vt2 -nolisten tcp -noreset -logfile /tmp/am/Xorg.$N.log > /tmp/am/xorg.$N.out 2>&1 &
for i in $(seq 1 60); do [ -S /tmp/.X11-unix/X0 ] && break; sleep 1; done
grep -o "glamor X acceleration enabled" /tmp/am/Xorg.$N.log'
  grep -o -E "/[^ ]*libgallium[^ ]*" /proc/$(pidof Xorg)/maps | sort -u
  chroot /e8 /bin/sh -c 'timeout 60 env DISPLAY=:0 x8-redirect' > $A/redirect.$n.txt 2>&1
  grep -E "fill|RESULT" $A/redirect.$n.txt | head -3; tail -1 $A/redirect.$n.txt
  sleep 30; echo "kernel: $(km | grep -c -iE 'fault|timeout|reset') fault/timeout/reset lines so far"
  pkill -x Xorg; for i in $(seq 1 20); do pidof Xorg > /dev/null || break; sleep 1; done
  pidof Xorg > /dev/null && echo "Xorg did not exit"
}
run 1 250 TABOR_POLARIS11_LE_IB=1 TABOR_NATIVE_VERTEX_DATA=1
run 2 251
run 3 251 TABOR_NATIVE_VERTEX_DATA=1
run 4 250
sleep 5; kill $K; km > $A/kmsg.log; echo "=== kernel log (no PWR_TRACE)"; grep -iE "amdgpu|drm" $A/kmsg.log | tail -40
echo "taint=$(cat /proc/sys/kernel/tainted)"
