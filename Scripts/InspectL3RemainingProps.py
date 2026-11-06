import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RemainingPropsAudit';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
rows=[]
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m or not c.is_visible() or '/Engine/BasicShapes/' not in m.get_path_name():continue
  label=a.get_actor_label();p=a.get_actor_location();o,e=a.get_actor_bounds(False)
  row=dict(object=a.get_name(),label=label,type=a.get_class().get_name(),component=c.get_name(),mesh=m.get_name(),size_cm=[e.x*2,e.y*2,e.z*2],position=[p.x,p.y,p.z],tags=[str(t) for t in a.tags],folder=str(a.get_folder_path()),collision=str(c.get_collision_enabled()),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())])
  if label.startswith('L3Art_Bench'):category='bench'
  elif label.startswith(('L3Art_LanternPost','L3Art_LanternBox','L3Art_LanternRoof')):category='street_lamp'
  elif label.startswith('L3Art_Fountain_'):category='fountain_structure'
  elif label.startswith('L3Art_Lever_'):category='lever'
  elif label.startswith('L3L2_'):category='finished_ground_or_vegetation_base'
  elif label.startswith('L3Reuse_'):category='reused_water_surface'
  elif isinstance(a,u.WML3FountainVisual):category='technical_water_effect'
  elif isinstance(a,(u.WML3Block,u.WML2CloudPiece)):category='gameplay_geometry'
  elif label.startswith('L3Art_') and ('RuneFin' in label or 'Crossbar' in label or 'Socket' in label):category='mechanism_mount'
  elif label.startswith('L3Art_L3_Recharge'):category='recharge_mount'
  elif label.startswith('L3Art_') and any(v in label for v in ['Pillar','Lintel','_Rune']):category='mirror_frame'
  else:category='other_structure'
  row['category']=category;rows.append(row)
paths=['/Game/Art/L2/Quaternius/Meshes/Props/SM_Bench','/Game/Art/L2/Quaternius/Meshes/Props/SM_Chair_1','/Game/Art/L2/Quaternius/Meshes/Props/SM_Stool','/Game/Art/L2/Quaternius/Meshes/Props/SM_Lantern_Wall','/Game/Art/L2/MechanismSamples/Meshes/SM_FrostedMintLantern','/Game/Art/L2/Quaternius/Meshes/Village/SM_Prop_Support','/Game/Art/L2/Quaternius/Meshes/Village/SM_Prop_WoodenFence_Single','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001','/Game/Art/L2/Quaternius/Meshes/Props/SM_Table_Large','/Game/Art/L2/Quaternius/Meshes/Props/SM_Crate_Wooden','/Game/Art/L2/Quaternius/Meshes/Props/SM_Barrel','/Game/Art/L2/Quaternius/Meshes/Props/SM_Stall_Empty']
assets=[]
for path in paths:
 m=u.load_asset(path);assert m,path;b=m.get_bounds();s=b.box_extent*2
 assets.append(dict(path=path,size_cm=[s.x,s.y,s.z],materials=[m.get_material(i).get_path_name() if m.get_material(i) else None for i in range(len(m.static_materials))]))
(O/'inventory.json').write_text(json.dumps(dict(actors=rows,assets=assets,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('L3_REMAINING_SIMPLE_PROPS_AUDIT_OK')
