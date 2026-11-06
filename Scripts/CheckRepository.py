"""Portable repository checks; inspect staged/committed content, not UE caches."""
import json
import configparser
from pathlib import PurePosixPath
import re
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args])


paths = git("ls-files", "-z").decode("utf-8").split("\0")
# Batch index reads avoid launching two Git processes per Unreal asset on Windows.
asset_paths = [p for p in paths if p.endswith(('.uasset', '.umap', '.ubulk', '.uexp', '.uptnl'))]
request = ''.join(':' + p + '\n' for p in asset_paths).encode('utf-8')
raw = subprocess.check_output(['git', 'cat-file', '--batch'], input=request)
index_assets = {}
offset = 0
for path in asset_paths:
    end = raw.index(b'\n', offset)
    size = int(raw[offset:end].split()[-1])
    offset = end + 1
    index_assets[path] = raw[offset:offset + size]
    offset += size + 1
attr_raw = subprocess.check_output(['git', 'check-attr', '--cached', '-z', '--stdin', 'filter', 'lockable'], input=('\0'.join(asset_paths)+'\0').encode('utf-8')).decode('utf-8').split('\0')
asset_attrs = {}
for i in range(0, len(attr_raw)-2, 3):
    path, key, value = attr_raw[i:i+3]
    asset_attrs[path] = asset_attrs.get(path, '') + f'{path}: {key}: {value}\n'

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
        pointer = index_assets[path]
        if not re.fullmatch(rb"version https://git-lfs.github.com/spec/v1\noid sha256:[0-9a-f]{64}\nsize [0-9]+\n", pointer):
            errors.append("UE asset is not a canonical LFS pointer: " + path)
        attributes = asset_attrs[path]
        if ": filter: lfs" not in attributes or ": lockable: unset" not in attributes:
            errors.append("Expected LFS storage with LFS locking disabled for Anchorpoint: " + path)

project = json.loads(git("show", ":MissingWaterCity.uproject"))
if sorted(p for p in paths if p.endswith('.uproject')) != ['MissingWaterCity.uproject']:
    errors.append('Expected exactly one project entry: MissingWaterCity.uproject')
if not any(m.get('Name') == 'WaterMirrorTown' for m in project.get('Modules', [])):
    errors.append('Unified project must retain the WaterMirrorTown runtime module')
engine_config = git('show', ':Config/DefaultEngine.ini').decode('utf-8-sig')
if 'EditorStartupMap=/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration' not in engine_config:
    errors.append('Unified project must open the integrated teammate L1 art map')
if project.get("EngineAssociation") not in {"5.8", "{ED40940C-4119-F0AB-D508-23AC6A332AF5}"}:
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
