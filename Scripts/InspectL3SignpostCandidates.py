import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SignpostCandidates';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
rows=[]
for a in sc.get_all_level_actors():
 label=a.get_actor_label()
 if isinstance(a,u.TextRenderActor) and a.text_render.is_visible():
  p=a.get_actor_location();rows.append(dict(type='text',label=label,name=a.get_name(),text=str(a.text_render.get_editor_property('text')),pos=[p.x,p.y,p.z],tags=[str(t) for t in a.tags]))
 elif label.startswith(('L3Art_SignBoard_','L3Art_SignPost_','L3Art_RouteIntel_','L3Art_WrongWay_','L3Art_TerraceGuide_','L3Art_Choice')):
  c=a.get_component_by_class(u.StaticMeshComponent)
  if c and c.is_visible():rows.append(dict(type='proxy',label=label,mesh=c.static_mesh.get_path_name(),tags=[str(t) for t in a.tags]))
assets=[]
for path in ['/Game/Art/L2/Quaternius/Meshes/Village/SM_Floor_WoodDark','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_2_001','/Game/Art/L2/Quaternius/Meshes/Village/SM_Prop_Support','/Game/Art/L2/Quaternius/Meshes/Village/SM_Prop_WoodenFence_Single']:
 m=u.load_asset(path);assert m;b=m.get_bounds();s=b.box_extent*2
 assets.append(dict(path=path,size_cm=[s.x,s.y,s.z],materials=[m.get_material(i).get_path_name() if m.get_material(i) else None for i in range(len(m.static_materials))]))
(O/'project-audit.json').write_text(json.dumps(dict(signs=rows,existing_candidates=assets,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('L3_SIGNPOST_ASSET_SEARCH_OK')
