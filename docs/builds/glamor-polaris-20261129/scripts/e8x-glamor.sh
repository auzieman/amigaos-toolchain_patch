#!/bin/sh
# glamor fault on the A1222 (run on the board, after e8x-stage.sh): amdgpu with polaris11_le_user_ib=1,
# Xorg :0 on vt2 with modesetting + glamor in the /e8 chroot (linux-be Mesa 26.2.3, EGL/GLES2), then
# core X drawing (x8-redirect), E, Terminology and elementary_test on it. After each step: the kernel
# log lines since the last step that report a GPU/VM fault, ring timeout or reset. Output: /e8/tmp/g/
# Arguments are environment assignments for Xorg only (e.g. TABOR_POLARIS11_LE_IB=1); the clients draw
# with software_x11, so Xorg/glamor is the only GL user. The libgallium Xorg mapped is printed.
lsmod | grep -q '^amdgpu' || modprobe amdgpu polaris11_le_user_ib=1
sleep 3; dmesg -c > /dev/null
G=/e8/tmp/g; mkdir -p $G; chmod 1777 $G
step() { echo "== $1"; dmesg -c | grep -i -E "fault|VM_CONTEXT|timeout|reset|ring .* test|error" | head -20; }
echo "Xorg environment: ${*:-(none)}"; export XENV="$*"
chroot /e8 /bin/sh -c 'export LD_LIBRARY_PATH=/opt/a1222-gl-spe3/lib HOME=/tmp
env $XENV Xorg :0 vt2 -nolisten tcp -noreset -logfile /tmp/g/Xorg.0.log > /tmp/g/xorg.out 2>&1 &
for i in $(seq 1 30); do [ -S /tmp/.X11-unix/X0 ] && break; sleep 1; done
grep -i -E "glamor|EGL|GLES|GL_RENDERER|modeset\(0\): (Output|Using)|AccelMethod|(EE)" /tmp/g/Xorg.0.log | head -20'
grep -o -E "/[^ ]*libgallium[^ ]*" /proc/$(pidof Xorg)/maps | sort -u
step "Xorg start"
chroot /e8 /bin/sh -c 'DISPLAY=:0 x8-redirect | tail -1'
step "core drawing through glamor (x8-redirect)"
chroot /e8 /bin/sh -c 'mkdir -p /tmp/tabor-runtime; chown 1000:1000 /tmp/tabor-runtime; chmod 700 /tmp/tabor-runtime
U="export HOME=/home/tabor USER=tabor DISPLAY=:0 XDG_RUNTIME_DIR=/tmp/tabor-runtime ECORE_EVAS_ENGINE=software_x11 ELM_ENGINE=software_x11 E_CONF_PROFILE=standard;"
su -s /bin/sh tabor -c "$U dbus-run-session -- enlightenment_start -nopause > /tmp/g/e.log 2>&1 &"
sleep 60; DISPLAY=:0 x8-shot /tmp/g/shot-e.ppm | tail -1
su -s /bin/sh tabor -c "$U terminology > /tmp/g/term.log 2>&1 & elementary_test > /tmp/g/elmt.log 2>&1 &"
sleep 30; DISPLAY=:0 x8-shot /tmp/g/shot-clients.ppm | grep -E "WINDOW 0x[46]00002|saved"'
step "E, Terminology and elementary_test on glamor"
grep -c . /e8/tmp/g/Xorg.0.log; grep -E "\(EE\)" /e8/tmp/g/Xorg.0.log | head -5
echo "taint=$(cat /proc/sys/kernel/tainted)"
