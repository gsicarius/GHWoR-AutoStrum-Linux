#!/usr/bin/env python3
"""Restore the pinned upstream dependencies and local Linux/UI fixes."""
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
for dep in json.loads((root / "dependencies.json").read_text())["dependencies"]:
    dest = root / "source" / dep["path"]
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "remote", "add", "origin", dep["url"]], check=True)
        subprocess.run(["git", "-C", str(dest), "fetch", "--depth=1", "origin", dep["commit"]], check=True)
        subprocess.run(["git", "-C", str(dest), "checkout", "--detach", "FETCH_HEAD"], check=True)
    revision = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
    if revision != dep["commit"]:
        raise RuntimeError(f"Revisión inesperada en {dest}: {revision}")
    subprocess.run(["git", "-C", str(dest), "submodule", "update", "--init", "--recursive"], check=True)
    if dep["patch"]:
        patch = root / "patches" / dep["patch"]
        applied = subprocess.run(["git", "-C", str(dest), "apply", "--reverse", "--check", str(patch)],
                                 capture_output=True)
        if applied.returncode:
            subprocess.run(["git", "-C", str(dest), "apply", str(patch)], check=True)
