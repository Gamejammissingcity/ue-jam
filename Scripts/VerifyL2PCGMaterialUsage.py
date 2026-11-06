import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ae=u.get_editor_subsystem(u.EditorAssetSubsystem);materials={}
for p in ae.list_assets('/Game/Art/L2/PCGBuildings/Meshes',recursive=True,include_folder=False):
 mesh=u.load_asset(p)
 if isinstance(mesh,u.StaticMesh):
  for i in range(len(mesh.static_materials)):
   m=mesh.get_material(i)
   if m:materials[m.get_path_name()]=bool(m.get_editor_property('used_with_instanced_static_meshes'))
assert len(materials)==15 and all(materials.values()),materials
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
count=sum(c.get_instance_count() for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(u.InstancedStaticMeshComponent) if c.static_mesh and '/PCGBuildings/' in c.static_mesh.get_path_name());assert count==48,count
u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'MAP CHECK')
(r/'Artifacts/L2-PCG-material-verified.json').write_text(json.dumps(dict(saved_usage_flags=materials,material_count=15,persisted_instances=count),indent=2));u.log('L2_PCG_MATERIAL_VERIFY_OK')
