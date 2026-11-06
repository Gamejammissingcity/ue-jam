import unreal as u,json,ast,shutil,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/StreetFurniture';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag('L3_StreetFurniture') for a in actors)
tree=ast.parse((R/'Scripts/HideL3PlaceholderMarkers.py').read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'signature','exec'))
before={a.get_name():signature(a) for a in actors};labels={a.get_actor_label():a for a in actors};mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeStreetFurniture.umap';assert not backup.exists() or hashlib.sha256(backup.read_bytes()).digest()==hashlib.sha256(mp.read_bytes()).digest();shutil.copy2(mp,backup)
(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False))
created=[];hidden=[]
def add(path,label,x,y,z,size,tags,mats=None):
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(label);a.set_folder_path('L3/Art/StreetFurniture');a.tags=[u.Name(t) for t in tags if t!='L3_SetDress']+[u.Name('L3_StreetFurniture')];c=a.static_mesh_component;m=u.load_asset(path);assert m;c.set_static_mesh(m);b=m.get_bounds();e=b.box_extent;a.set_actor_scale3d(u.Vector(size[0]/(e.x*2),size[1]/(e.y*2),size[2]/(e.z*2)))
 if mats:
  for i,p in enumerate(mats):
   mat=u.load_asset(p);assert mat;c.set_material(i,mat)
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);a.set_actor_enable_collision(False)
 o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+x-o.x,p.y+y-o.y,p.z+z-o.z+e.z),False,False)
 created.append(dict(label=label,object=a.get_name(),mesh=path,bottom=z,size=size));return a
for i in range(7):
 post=labels['L3Art_LanternPost'+str(i)];p=post.get_actor_location();o,e=post.get_actor_bounds(False);z=o.z-e.z;tags=[str(t) for t in post.tags]
 add('/Game/Art/L2/Quaternius/Meshes/Props/SM_Bench','L3Furniture_Bench'+str(i),p.x+180,p.y,z,(240,65,55),tags)
 add('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001','L3Furniture_LampPost'+str(i),p.x,p.y,z,(30,33,350),tags)
 base='/Game/Art/L2/MechanismSamples/'
 add(base+'Meshes/SM_FrostedMintLantern','L3Furniture_Lantern'+str(i),p.x,p.y,z+347,(128,128,175.5),tags,[base+'M_FrostedMint',base+'M_AgedCopper',base+'M_WarmLampCore',base+'M_CreamGoldInlay'])
 for suffix in ['BenchSeat'+str(i),'BenchBack'+str(i),'BenchLeg'+str(i)+'_100','BenchLeg'+str(i)+'_260','LanternPost'+str(i),'LanternBox'+str(i),'LanternRoof'+str(i)]:
  a=labels['L3Art_'+suffix];c=a.static_mesh_component;hidden.append(dict(object=a.get_name(),label=a.get_actor_label()));c.set_visibility(False,False);c.set_cast_shadow(False)
assert len(hidden)==49 and len(created)==21
assert before=={a.get_name():signature(a) for a in actors}
assert ed.save_current_level()
(O/'report.json').write_text(json.dumps(dict(created=created,hidden=hidden,original_actor_count=len(actors),actor_count=len(sc.get_all_level_actors()),original_collision_interaction_transforms_unchanged=True,no_new_lights=True,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('STREET_FURNITURE_APPLY_OK')
