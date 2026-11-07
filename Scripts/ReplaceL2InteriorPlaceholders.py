import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/InteriorFinal';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);at=u.AssetToolsHelpers.get_asset_tools();assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
for name in ['SM_L2OvalMirrorFrame','SM_L2OvalMirrorGlass','SM_L2CappedTimberPost']:
 path='/Game/Art/L2/Detail/Meshes/'+name
 if not ae.does_asset_exist(path):
  t=u.AssetImportTask();t.filename=str(out/(name+'.obj'));t.destination_path='/Game/Art/L2/Detail/Meshes';t.destination_name=name;t.automated=True;t.save=True;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;at.import_asset_tasks([t])
 assert u.load_asset(path),name
wood=u.load_asset('/Game/Art/L2/UserPack/Materials/MI_StairWarmWood');hidden=u.load_asset('/Game/Art/L2/Detail/Pharmacy/M_Pharmacy_CollisionOnly');glass=u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Mirror');assert wood and hidden and glass
aa=list(sc.get_all_level_actors())
def pose(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(v,4) for v in [*p.to_tuple(),q.pitch,q.yaw,q.roll,*s.to_tuple()]]
def collision(a):
 c=a.static_mesh_component;return dict(pose=pose(a),mesh=c.static_mesh.get_path_name(),enabled=a.get_actor_enable_collision(),profile=str(c.get_collision_profile_name()))
protected={a.get_name():pose(a) for a in aa if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector,u.Light)) or a.get_actor_label()=='L2Pack_InteriorStairs' or a.actor_has_tag('L2WesternPharmacy')}
def get(n):return next(a for a in aa if a.get_actor_label()==n)
def center(a,p):
 q,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*p)-q,False,False)
def fit(a,path,p,size,rot=u.Rotator()):
 c=a.static_mesh_component;m=u.load_asset(path);assert m,path;c.set_static_mesh(m);a.set_actor_rotation(rot,False);e=m.get_bounds().box_extent;a.set_actor_scale3d(u.Vector(*[size[i]/max(2*e.to_tuple()[i],.001) for i in range(3)]));center(a,p);a.set_actor_enable_collision(False);c.set_collision_profile_name('NoCollision');a.tags=list(a.tags)+[u.Name(t) for t in ['L2InteriorFinal','NoCollision'] if not a.actor_has_tag(t)];return a
added=[]
def add(n,path,p,size,rot=u.Rotator(),tags=None,mat=wood):
 label='L2Final_'+n;existing=[a for a in aa if a.get_actor_label()==label];a=existing[0] if existing else sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(label);a.set_folder_path('L2/Art/InteriorFinal');fit(a,path,p,size,rot)
 for i in range(a.static_mesh_component.get_num_materials()):a.static_mesh_component.set_material(i,mat)
 for tag in tags or []:
  if not a.actor_has_tag(tag):a.tags=list(a.tags)+[u.Name(tag)]
 added.append(a.get_actor_label());return a
trim='/Game/Art/L2/Detail/Meshes/SM_PharmacyTrimBeveled';post='/Game/Art/L2/Detail/Meshes/SM_L2CappedTimberPost';proxies={}
for a in aa:
 label=a.get_actor_label()
 if label.startswith(('L2Interior_StairRail','L2Interior_StairPost')) or label in ['L2Interior_AtticRail','L2Interior_AtticPost','L2Interior_Landing']:
  proxies[a.get_name()]=collision(a);c=a.static_mesh_component;p,_=a.get_actor_bounds(False);s=a.get_actor_scale3d();size=[abs(v)*100 for v in s.to_tuple()];ispost='Post' in label
  mesh=post if ispost else '/Game/Art/L2/Quaternius/Meshes/Village/SM_Floor_WoodDark' if label=='L2Interior_Landing' else trim
  if ispost:size=[max(size[0],13),max(size[1],13),size[2]]
  add(a.get_name(),mesh,p.to_tuple(),size,a.get_actor_rotation(),[str(t) for t in a.tags if str(t) in ['Reality','Memory']])
  for i in range(c.get_num_materials()):c.set_material(i,hidden)
# Keep the old visual actor identities and world tags; the interaction WMNodes are separate.
a=get('Visual_ReturnL2');fit(a,'/Game/Art/L2/Detail/Meshes/SM_L2OvalMirrorFrame',(750,750,620),(104,8,156),u.Rotator(yaw=-20));a.static_mesh_component.set_material(0,wood)
add('ReturnMirrorGlass','/Game/Art/L2/Detail/Meshes/SM_L2OvalMirrorGlass',(750,750,620),(88,.1,140),u.Rotator(yaw=-20),['Memory'],glass)
for i,x in enumerate([716,784]):add('MirrorFoot'+str(i),trim,(x,750,548),(16,46,16),tags=['Memory'])
a=get('Visual_Clue');fit(a,'/Game/Art/L2/Quaternius/Meshes/Props/SM_BookStand',(560,750,590),(55,45,100),u.Rotator(yaw=180))
# Clear inherited gold override so the stand uses the original wood atlas.
for i,slot in enumerate(a.static_mesh_component.static_mesh.static_materials):a.static_mesh_component.set_material(i,slot.material_interface)
add('CluePharmacopoeia','/Game/Art/L2/Quaternius/Meshes/Props/SM_Book_7',(560,750,644),(45,32,10),u.Rotator(pitch=20,yaw=180),['Memory'],u.load_asset('/Game/Art/L2/Quaternius/Materials/M_Props_MI_Trim_Props_Vertex'))
assert all(pose(a)==protected[a.get_name()] for a in sc.get_all_level_actors() if a.get_name() in protected)
assert all(collision(a)==proxies[a.get_name()] for a in sc.get_all_level_actors() if a.get_name() in proxies)
assert ed.save_current_level();report=dict(added=added,collision_proxies=proxies,protected=protected,marker_replacements=['Visual_ReturnL2','Visual_Clue'],reload_verified=False);(out/'report.json').write_text(json.dumps(report,indent=2))
assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sc.get_all_level_actors());assert all(pose(a)==protected[a.get_name()] for a in aa if a.get_name() in protected);assert all(collision(a)==proxies[a.get_name()] for a in aa if a.get_name() in proxies)
report['reload_verified']=True;(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_INTERIOR_FINAL_OK')
