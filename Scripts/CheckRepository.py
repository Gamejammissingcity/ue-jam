"""Portable repository checks; inspect staged/committed content, not UE caches."""
import json
import configparser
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
        if ": filter: lfs" not in attributes or ": lockable: unset" not in attributes:
            errors.append("Expected LFS storage with LFS locking disabled for Anchorpoint: " + path)

project = json.loads(git("show", ":MissingWaterCity.uproject"))
if sorted(p for p in paths if p.endswith('.uproject')) != ['MissingWaterCity.uproject']:
    errors.append('Expected exactly one project entry: MissingWaterCity.uproject')
if not any(m.get('Name') == 'WaterMirrorTown' for m in project.get('Modules', [])):
    errors.append('Unified project must retain the WaterMirrorTown runtime module')
engine_config = git('show', ':Config/DefaultEngine.ini').decode('utf-8-sig')
if 'EditorStartupMap=/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge' not in engine_config:
    errors.append('Unified project must open the teammate L1 map')
if project.get("EngineAssociation") != "5.8":
    errors.append("Unexpected engine association")
plugins = {p['Name']: p.get('Enabled') for p in project.get('Plugins', [])}
if plugins.get('Anchorpoint') is not True or plugins.get('GitSourceControl') is not False:
    errors.append('Expected Anchorpoint enabled and legacy Git provider disabled')
policy = configparser.ConfigParser()
policy.read_string(git('show', ':.ap/config.ini').decode('utf-8'))
if 'main' not in [part.strip() for part in policy.get('git', 'no_unlock_branches', fallback='').split(',')]:
    errors.append('Expected Anchorpoint main branch to retain locks after push')
if asset_count == 0:
    errors.append("No UE assets tracked")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Repository checks passed: {asset_count} UE files use LFS storage; Anchorpoint owns locking.")
