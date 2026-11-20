# SanDisk recovery and first-load staging

Laptop detects SanDisk Cruzer Glide03001919041721081205 at14.3GiB,
expected partitions a1221105-01/02. No I/O errors during checks. FAT read-only
check clean; boot.scr709bytes SHA256e5905665216e170cb4c6af4954f8ebee35810dc3427606bac9d485703f6d184d.
VLC shows fatload missing usb argument, producing bad-device error; not media
failure evidence. Correct command: fatload usb 0:1 0x09000000 /boot.scr.

Saved ext4 metadata image and available task logs under ignored
work/sandisk-check-20261106-001 before repair. Read-only check found unrecovered
journal/counter differences. Unmounted e2fsck-p recovered journal, subsequent
full read-only check clean. Recovered last candidate directory contains empty
kmsg files, so hang stage remains unknown. Physical flash health not comprehensively
proven; no errors found in this filesystem-level examination.

Staged verified403837663941f14ed2b2daf83847786074f3290f01e106f86a86855f2a504732
candidate in /root/polaris-next. Added test-first-load.sh (repo
scripts/test-polaris-first-load.sh), syntax checked but not yet hardware-run.
Refuses loaded AMDGPU, holds PCI match while resolving installed dependencies,
unloads only the never-bound original, inserts candidate, then explicitly binds
with continuous kmsg capture. No automatic run or boot/module default changes.
Post-copy unmount/full ext4 and FAT read-only checks clean. Safe to remove.
