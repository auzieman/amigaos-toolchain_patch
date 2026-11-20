"""Validate immutable quilt inputs before dispatching package workers."""
import hashlib
import json
from pathlib import Path


def validate_patch_series(project, plan):
    project = Path(project).resolve()
    def pinned(spec, owner):
        path = (project / spec["path"]).resolve()
        if not path.is_relative_to(project) or not path.is_file():
            raise ValueError(f"{owner}: missing or external patch input {spec['path']}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != spec["sha256"]:
            raise ValueError(f"{owner}: stale patch pin for {spec['path']}; expected {spec['sha256']}, actual {actual}")
        return path
    for package, spec in plan.get("patch_series", {}).items():
        series = json.loads(pinned(spec, package).read_text())
        for patch in series["patches"]:
            pinned(patch, package)
