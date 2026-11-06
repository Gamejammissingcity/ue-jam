import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');rows=[];meshes={}
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m:continue
  path=m.get_path_name();basic=path.startswith('/Engine/BasicShapes/')
  ts=[c.get_instance_transform(i,world_space=True) for i in range(c.get_instance_count())] if isinstance(c,u.InstancedStaticMeshComponent) else [c.get_world_transform()]
  b=m.get_bounds()
  for i,t in enumerate(ts):
   p=u.MathLibrary.transform_location(t,b.origin);inside=210<p.x<1740 and -900<p.y<1200 and -50<p.z<1000
   if not inside and not (basic and 100<p.x<1800 and -950<p.y<1250 and -50<p.z<1000):continue
   materials=[c.get_material(j).get_path_name() if c.get_material(j) else '' for j in range(c.get_num_materials())]
   row=dict(actor=a.get_actor_label(),name=a.get_name(),class_name=a.get_class().get_name(),component=c.get_name(),instance=i if isinstance(c,u.InstancedStaticMeshComponent) else None,mesh=path,basic=basic,inside=inside,center=[round(v,2) for v in p.to_tuple()],tags=[str(v) for v in a.tags],visible=c.is_visible(),hidden_game=bool(a.get_editor_property('hidden')),materials=materials,collision=str(c.get_collision_enabled()),scale=list(t.scale3d.to_tuple()))
   rows.append(row)
(r/'Artifacts/L2-interior-placeholder-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8');u.log('L2_INTERIOR_PLACEHOLDER_AUDIT_OK rows='+str(len(rows)))
