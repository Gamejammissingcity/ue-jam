"""Portable repository checks; inspect staged/committed content, not UE caches."""
import json
from pathlib import PurePosixPath
import re
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


paths = git("ls-files", "-z").decode("utf-8").split("\0")
errors = []
asset_count = 0
for path in filter(None, paths):
    parts = PurePosixPath(path).parts
    if any(part in {"Saved", "Intermediate", "Binaries", "DerivedDataCache", ".vs"} for part in parts):
        errors.append("Generated file is tracked: " + path)
    if parts[0] in {"Artifacts", "Releases", "Backups"}:
        errors.append("Local output is tracked: " + path)
    if PurePosixPath(path).suffix.lower() in {".uasset", ".umap", ".ubulk", ".uexp", ".uptnl"}:
        asset_count += 1
        pointer = git("show", ":" + path)
        if not re.fullmatch(rb"version https://git-lfs.github.com/spec/v1\noid sha256:[0-9a-f]{64}\nsize [0-9]+\n", pointer):
            errors.append("UE asset is not a canonical LFS pointer: " + path)
        attributes = git("check-attr", "--cached", "filter", "lockable", "--", path).decode("utf-8")
        if ": filter: lfs" not in attributes or ": lockable: set" not in attributes:
            errors.append("Missing LFS/lockable attributes: " + path)

project = json.loads(git("show", ":JamGame.uproject"))
if project.get("EngineAssociation") != "5.7":
    errors.append("Unexpected engine association")
if asset_count == 0:
    errors.append("No UE assets tracked")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Repository checks passed: {asset_count} UE files stored as lockable LFS pointers.")
