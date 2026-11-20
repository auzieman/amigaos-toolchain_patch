#!/usr/bin/env python3
"""Check tracked A1222 package milestones against reference seeds and build inventory."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
load=lambda p:json.loads((root/p).read_text())
manifest=load('profiles/images/a1222-packages.json')
baseline=load('profiles/images/vm132-session-baseline.json')['package_seeds']
builder=load('profiles/images/debian-package-builder.json')
stages=manifest['stages']
for name,stage in stages.items():
    packages=stage['packages']
    assert len(packages)==len(set(packages)),f'duplicate package in {name}'
    assert packages and stage['acceptance']
all_packages=set().union(*(set(s['packages']) for s in stages.values()))
required=set(baseline['installation']+baseline['session']+baseline['graphics']+baseline['desktop']+baseline['desktop_services']+baseline['optional_login_manager']+baseline['graphics_tests'])
missing=required-all_packages
assert not missing,'VM132 baseline seeds missing: '+', '.join(sorted(missing))
assert {'xserver-xorg-core','xserver-common','xauth','x11-common','keyboard-configuration','xinit','x11-xserver-utils','xterm'} <= set(stages['x11']['packages'])
assert {'lightdm','lightdm-gtk-greeter','enlightenment','terminology','terminology-data'} <= set(stages['workstation']['packages'])
print(json.dumps({'status':'tracked','stage_counts':{k:len(v['packages']) for k,v in stages.items()},'builder_sources':len(builder['packages']),'target_seeds':len(all_packages)},indent=2))
