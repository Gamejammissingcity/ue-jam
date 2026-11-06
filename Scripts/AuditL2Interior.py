import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ls=u.get_editor_subsystem(u.LevelEditorSubsystem);s=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
rows=[]
for a in s.get_all_level_actors():
 p=a.get_actor_location()
 if 100<p.x<1850 and -1000<p.y<1250 and p.z<1450:
  b,e=a.get_actor_bounds(False);row=dict(name=a.get_name(),label=a.get_actor_label(),cls=a.get_class().get_name(),pos=[p.x,p.y,p.z],bounds=[b.x,b.y,b.z,e.x,e.y,e.z],tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision())
  if isinstance(a,u.StaticMeshActor):
   c=a.static_mesh_component;row.update(mesh=c.static_mesh.get_path_name() if c.static_mesh else '',visible=c.is_visible())
  rows.append(row)
(r/'Artifacts/l2-interior-audit.json').write_text(json.dumps(rows,indent=2))
u.log('INTERIOR_AUDIT_OK')
