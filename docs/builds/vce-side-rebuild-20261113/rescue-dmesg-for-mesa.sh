#!/bin/sh
# Diagnostic PATH wrapper: retain real kernel timestamps, remove syslog priority.
# Requires printk /sys/module/printk/parameters/time=Y; never invent timestamps.
/bin/dmesg | while IFS= read -r line; do
    case "$line" in
        '<'*'>'*) line=${line#*>} ;;
    esac
    printf '%s\n' "$line"
done
