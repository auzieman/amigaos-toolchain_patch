# Development-root rescue init

`rescue-init.c` is an image-owned diagnostic PID1, built with the selected
GCC14 SPE compiler as a static executable. It mounts devtmpfs, proc, sysfs,
run/tmpfs and devpts before starting Bash on ttyS0 with a controlling terminal.
It does not configure packages or replace Debian's final init/login setup.
The `--check` option prints mounts, lscpu and lsmem, then pauses for inspection.
Use only in an explicitly labelled development rescue initramfs.

The retained e500v2 kernel exposes CPU sysfs: two e500v2 CPUs are visible after
sysfs is mounted. It does not expose the memory-block interface required by
lsmem and has CONFIG_POSIX_MQUEUE disabled. Those remaining kernel limits
cannot be repaired by creating directories or reporting fabricated mount state.
The final base must boot normal Debian init with device/session setup.
