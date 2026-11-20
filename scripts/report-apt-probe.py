#!/usr/bin/env python3
"""Capture an APT simulation as a reviewable, version-aware JSON report.

Run in the same environment and against the same indexes as the build. This
reports a proposed plan only: constraints are checked, not imposed on APT.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--target', required=True, help='Source or build target under review')
p.add_argument('--constraint', action='append', default=[], metavar='PACKAGE=VERSION', help='Required exact binary version; include :architecture where needed')
p.add_argument('--log', type=Path, help='Existing APT simulation output')
p.add_argument('--exit-code', type=int, help='Exit code of existing simulation; omit if unknown')
p.add_argument('command', nargs=argparse.REMAINDER, help='APT simulation command, after --')
a = p.parse_args()
constraints = {}
for item in a.constraint:
    if '=' not in item or not all(item.split('=', 1)):
        p.error('--constraint requires PACKAGE=VERSION')
    name, version = item.split('=', 1)
    if name in constraints and constraints[name] != version:
        p.error('conflicting constraints for ' + name)
    constraints[name] = version
command = a.command[1:] if a.command[:1] == ['--'] else a.command
if bool(a.log) == bool(command):
    p.error('provide exactly one of --log or a simulation command')
if command:
    if Path(command[0]).name not in ('apt-get', 'apt') or not any(x in command for x in ('-s', '--simulate', '--dry-run', '--just-print', '--recon', '--no-act')):
        p.error('command must be an apt/apt-get simulation')
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, 'LC_ALL': 'C'})
    raw, exit_code = result.stdout, result.returncode
else:
    raw, exit_code = a.log.read_bytes(), a.exit_code
lines = raw.decode('utf-8', errors='replace').splitlines()
selected, removals, diagnostics = [], [], []
for line in lines:
    m = re.match(r'^Inst\s+(\S+)(?:\s+\[([^]]+)\])?\s+\((\S+)(?:\s+([^)]*))?\)', line)
    if m:
        name, old, version, origin = m.groups()
        arch = re.search(r'\[([^]]+)\]', origin or '')
        selected.append({'package': name, 'version': version, 'previous_version': old, 'architecture': arch.group(1) if arch else (name.rsplit(':', 1)[1] if ':' in name else None), 'origin': origin})
    elif line.startswith('Remv '):
        removals.append(line)
    elif re.search(r'(^E:|^W:|\b(?:Depends|Conflicts|Breaks):|ERR_UNSOLVABLE|unmet dependencies|not installable)', line, re.I):
        diagnostics.append(line.strip())
checks = []
for name, required in sorted(constraints.items()):
    matches = [x for x in selected if x['package'] == name or (':' in name and x['package'] == name.split(':', 1)[0] and x['architecture'] == name.split(':', 1)[1])]
    checks.append({'package': name, 'required_version': required, 'selected_versions': sorted({x['version'] for x in matches}), 'status': ('unobserved' if not matches else 'matches' if all(x['version'] == required for x in matches) else 'mismatch')})
report = {'schema': 'tabor.apt-probe.v1', 'target': a.target, 'command': command or None, 'exit_code': exit_code, 'solver_succeeded': None if exit_code is None else exit_code == 0, 'log_sha256': hashlib.sha256(raw).hexdigest(), 'log_file': str(a.log) if a.log else None, 'selected_packages': selected, 'removals': removals, 'diagnostics': diagnostics, 'constraints': checks, 'note': 'Selections are solver proposals, not installed or built packages; an unobserved constraint is not verified.'}
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(report, indent=2) + '\n')
if command:
    a.output.with_suffix(a.output.suffix + '.log').write_bytes(raw)
