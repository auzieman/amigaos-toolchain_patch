#!/bin/sh
# glamor fills (board side, fresh boot, after staging): x8-fill (offscreen GLES3, no Xorg) per Mesa and
# switch. 251 is auzieman's Mesa with the LE-IB-follows-kernel fix, so no case needs the variable and none
# should fault. Kernel log captured raw from /dev/kmsg, filtered at the end.
lsmod | grep -q '^amdgpu' || modprobe amdgpu polaris11_le_user_ib=1
sleep 3; echo "polaris11_le_user_ib=$(cat /sys/module/amdgpu/parameters/polaris11_le_user_ib) $(uname -r)"
A=/e8/tmp/af; mkdir -p $A; cat /dev/kmsg > $A/kmsg.raw & K=$!
run() { lib=$1; shift; echo "=== Mesa $lib, env: ${*:-(none)}"; sh /tmp/e8x-mesa-swap.sh $lib | head -1
  export XENV="$*"; chroot /e8 /bin/sh -c 'timeout 60 env LD_LIBRARY_PATH=/opt/a1222-gl-spe3/lib $XENV x8-fill 2>&1 | grep -v TABOR_IB_SERIALIZED'
  echo "kernel: $(grep -v PWR_TRACE $A/kmsg.raw | grep -c -iE 'fault|timeout|reset') fault/timeout/reset lines so far"; }
run 262
run 251
run 251 TABOR_NATIVE_VERTEX_DATA=1
run 251 AMD_DEBUG=vs,ps
run 251 TABOR_NATIVE_VERTEX_DATA=1 AMD_DEBUG=vs,ps
sleep 3; kill $K; grep -v PWR_TRACE $A/kmsg.raw | cut -d';' -f2- > $A/kmsg.log
grep -iE "fault|timeout|reset|VM_CONTEXT" $A/kmsg.log | head -20; echo "taint=$(cat /proc/sys/kernel/tainted)"
