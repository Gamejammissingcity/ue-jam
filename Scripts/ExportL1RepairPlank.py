"""Export a working copy for rigid principal-axis alignment, preserving the original asset."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir()).resolve();out=root/'SourceArt/L1/TGJ_L1_20261102/Structures'
mesh=unreal.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_2_001');assert mesh
task=unreal.AssetExportTask();task.object=mesh;task.filename=str(out/'plank-native.obj')
task.automated=True;task.prompt=False;task.replace_identical=True
assert unreal.Exporter.run_asset_export_task(task)
b=mesh.get_bounds()
(out/'plank-native-bounds.json').write_text(json.dumps(dict(origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z])),encoding='utf-8')
