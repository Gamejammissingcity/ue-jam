import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
rows=[]
for a in sc.get_all_level_actors():
 if 'Interior' in a.get_actor_label() and isinstance(a,u.StaticMeshActor):
  c=a.static_mesh_component;p,e=a.get_actor_bounds(False);rows.append(dict(label=a.get_actor_label(),mesh=c.static_mesh.get_path_name() if c.static_mesh else '',center=list(p.to_tuple()),size=list((e*2).to_tuple()),tags=[str(t) for t in a.tags],materials=[m.get_path_name() if m else '' for m in c.get_materials()],collision=a.get_actor_enable_collision()))
(r/'Artifacts/L2-pharmacy-before.json').write_text(json.dumps(rows,indent=2))
u.log('PHARMACY_INVENTORY_OK')
