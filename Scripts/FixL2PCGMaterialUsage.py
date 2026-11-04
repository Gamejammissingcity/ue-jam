"""Persist instancing usage on every material used by L2 whole-building PCG meshes."""
import unreal as u,json,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
mapfile=r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap';before=hashlib.sha256(mapfile.read_bytes()).hexdigest()
materials={}
for path in ae.list_assets('/Game/Art/L2/PCGBuildings/Meshes',recursive=True,include_folder=False):
 mesh=u.load_asset(path)
 if not isinstance(mesh,u.StaticMesh):continue
 for i in range(len(mesh.static_materials)):
  m=mesh.get_material(i)
  if m:materials[m.get_path_name()]=m
assert len(materials)==15,len(materials)
for path,m in sorted(materials.items()):
 assert path.startswith('/Game/Art/L2/'),path
 u.MaterialEditingLibrary.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
 assert m.get_editor_property('used_with_instanced_static_meshes'),path
 u.MaterialEditingLibrary.recompile_material(m)
 assert ae.save_loaded_asset(m,only_if_is_dirty=False),path
assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==before
(r/'Artifacts/L2-PCG-material-fix.json').write_text(json.dumps(dict(saved_materials=sorted(materials),count=len(materials),usage='InstancedStaticMeshes',map_unchanged=True),indent=2))
u.log('L2_PCG_MATERIAL_USAGE_SAVED '+str(len(materials)))
