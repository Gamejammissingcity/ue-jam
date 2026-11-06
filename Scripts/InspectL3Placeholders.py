import unreal as u,json
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/PlaceholderCleanup';OUT.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
rows=[]
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh or '/Engine/BasicShapes/' not in mesh.get_path_name() or not c.is_visible():continue
  p=a.get_actor_location();row=dict(name=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),component=c.get_name(),mesh=mesh.get_name(),pos=[p.x,p.y,p.z],scale=str(a.get_actor_scale3d()),tags=[str(t) for t in a.tags],collision=str(c.get_collision_enabled()),actor_collision=a.get_actor_enable_collision(),folder=str(a.get_folder_path()))
  for prop in ['id','kind','world_filter','target','stair_group','timed','requires_flag']:
   try:row[prop]=str(a.get_editor_property(prop))
   except Exception:pass
  rows.append(row)
(OUT/'inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));u.log('PLACEHOLDER_INVENTORY_OK')
