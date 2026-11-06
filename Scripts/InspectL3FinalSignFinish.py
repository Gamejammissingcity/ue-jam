import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/FinalSignFinish';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());texts=[];bad=[]
def xyz(v):return [v.x,v.y,v.z]
boards=[]
for a in actors:
 c=a.get_component_by_class(u.StaticMeshComponent)
 if c and c.is_visible() and c.static_mesh and 'Board' in a.get_actor_label():
  p,e=a.get_actor_bounds(False);boards.append(dict(name=a.get_name(),label=a.get_actor_label(),pos=xyz(p),extent=xyz(e)))
for a in actors:
 if isinstance(a,u.TextRenderActor) and a.text_render.is_visible():
  p=a.get_actor_location();near=sorted(boards,key=lambda b:(u.Vector(*b['pos'])-p).length());texts.append(dict(name=a.get_name(),label=a.get_actor_label(),text=str(a.text_render.get_editor_property('text')),position=xyz(p),rotation=str(a.get_actor_rotation()),tags=[str(t) for t in a.tags],boards=near[:2]))
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.is_visible() or not c.static_mesh:continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m or any(t in m.get_path_name() for t in ['WorldGridMaterial','DefaultMaterial','DefaultSurfaceMaterial']):bad.append(dict(actor=a.get_name(),label=a.get_actor_label(),component=c.get_name(),slot=i,material=m.get_path_name() if m else None,mesh=c.static_mesh.get_path_name()))
(O/'inventory-before.json').write_text(json.dumps(dict(texts=texts,placeholder_materials=bad),ensure_ascii=False,indent=2),encoding='utf8');u.log('FINAL_SIGN_AUDIT_OK '+str(len(texts))+' '+str(len(bad)))
