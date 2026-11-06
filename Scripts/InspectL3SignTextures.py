import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SignTextures20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors())
def xyz(v):return [v.x,v.y,v.z]
rows=[]
for a in actors:
 if not isinstance(a,u.TextRenderActor) or not a.text_render.is_visible():continue
 value=str(a.text_render.get_editor_property('text'))
 if value not in ['OLD BRIDGE RECORD','DELIVERY RECORD','ARCHIVE MAP','WEST / OLD SHOP','EAST / NEW SHOP','MARKET','WEST: OLD SHOP | CANAL | EAST: NEW SHOP','TOWN ARCHIVE','RETURN','FINAL COURT','WEST ANCHOR','EAST ANCHOR','MARKET ANCHOR']:continue
 near=[]
 for b in actors:
  c=b.get_component_by_class(u.StaticMeshComponent)
  if not c or not c.is_visible() or not c.static_mesh:continue
  if 'Board' not in b.get_actor_label():continue
  p,e=b.get_actor_bounds(False);dist=(p-a.get_actor_location()).length()
  if dist<600:near.append(dict(name=b.get_name(),label=b.get_actor_label(),pos=xyz(p),extent=xyz(e),distance=dist,rotation=str(b.get_actor_rotation())))
 rows.append(dict(name=a.get_name(),label=a.get_actor_label(),text=value,pos=xyz(a.get_actor_location()),rotation=str(a.get_actor_rotation()),text_bounds=[xyz(v) for v in a.get_actor_bounds(False)],boards=sorted(near,key=lambda x:x['distance'])[:3]))
(O/'scene-before.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');u.log('SIGN_TEXTURE_AUDIT '+str(len(rows)))
