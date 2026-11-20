"""Stable navigation into retained build evidence; no package selection policy."""
import os
from pathlib import Path


def point(base, name, output):
    base, output = Path(base).resolve(), Path(output).resolve()
    if name not in ('current', 'queued') or not output.is_relative_to(base / 'work'):
        raise ValueError('Workspace links must name a retained work run')
    target = base / name
    if target.exists() and not target.is_symlink():
        raise ValueError('Refusing to replace a real workspace directory')
    temporary = base / ('.' + name + '.' + str(os.getpid()))
    try:
        temporary.symlink_to(output.relative_to(base))
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def started(base, output):
    point(base, 'current', output)
    queued = Path(base) / 'queued'
    if queued.is_symlink() and queued.resolve() == Path(output).resolve():
        queued.unlink()
