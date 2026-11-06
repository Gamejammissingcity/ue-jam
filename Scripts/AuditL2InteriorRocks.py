import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir());ls=u.get_editor_subsystem(u.LevelEditorSubsystem);s=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
rows=[]
for a in s.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m or not any(t in m.get_name().lower() for t in ['rock','pebble','stone']):continue
  if isinstance(c,u.InstancedStaticMeshComponent):
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,world_space=True);p=t.translation
    if 210<p.x<1740 and -900<p.y<1200 and p.z<540:rows.append(dict(actor=a.get_actor_label(),mesh=m.get_name(),component=c.get_name(),instance=i,pos=[p.x,p.y,p.z]))
  else:
   p,e=a.get_actor_bounds(False)
   if 210<p.x<1740 and -900<p.y<1200 and p.z<540:rows.append(dict(actor=a.get_actor_label(),mesh=m.get_name(),pos=[p.x,p.y,p.z]))
(R/'Artifacts/l2-interior-rocks.json').write_text(json.dumps(rows,indent=2))
