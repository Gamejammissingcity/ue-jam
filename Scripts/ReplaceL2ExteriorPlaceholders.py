"""Replace visible exterior placeholder art, keeping PCG points and gameplay unchanged."""
import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/ExteriorFinal';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);at=u.AssetToolsHelpers.get_asset_tools();assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
dest='/Game/Art/L2/Detail/Meshes/'
for name in ['SM_L2OrganicSoilPatch','SM_L2StoneBollard','SM_L2CloudCluster','SM_L2PlagueDoctor']:
 if not ae.does_asset_exist(dest+name):
  t=u.AssetImportTask();t.filename=str(out/(name+'.obj'));t.destination_path=dest.rstrip('/');t.destination_name=name;t.automated=True;t.save=True;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;at.import_asset_tasks([t])
 assert u.load_asset(dest+name),name
wood=u.load_asset('/Game/Art/L2/UserPack/Materials/MI_StairWarmWood');hidden=u.load_asset('/Game/Art/L2/Detail/Pharmacy/M_Pharmacy_CollisionOnly');mirror=u.load_asset('/Game/Art/L2/Detail/Materials/MI_ExteriorMirrorGlass') if ae.does_asset_exist('/Game/Art/L2/Detail/Materials/MI_ExteriorMirrorGlass') else u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Mirror');trim=u.load_asset(dest+'SM_PharmacyTrimBeveled');soil=u.load_asset(dest+'SM_L2OrganicSoilPatch');bollard=u.load_asset(dest+'SM_L2StoneBollard');cloud=u.load_asset(dest+'SM_L2CloudCluster');doctor=u.load_asset(dest+'SM_L2PlagueDoctor');aa=list(sc.get_all_level_actors())
materials={'Coat':'MI_Sage_Plaster','Leather':'MI_Ivory_Wood','Ivory':'MI_Ivory_Plaster','Brass':'MI_Ochre_Wood'}
for i,slot in enumerate(doctor.static_materials):
 name=str(slot.material_slot_name);key=next((x for x in materials if x.lower() in name.lower()),None);assert key,(name,materials);doctor.set_material(i,u.load_asset('/Game/Art/L2/BuildingStyle/Colors/'+materials[key]))
assert ae.save_loaded_asset(doctor)
def pose(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(x,4) for x in [*p.to_tuple(),q.pitch,q.yaw,q.roll,*s.to_tuple()]]
protected={a.get_name():pose(a) for a in aa if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector,u.Light)) or a.actor_has_tag('L2WesternPharmacy') or a.actor_has_tag('L2InteriorFinal') or a.get_actor_label().startswith('L2Interior_') or a.get_actor_label()=='L2Pack_InteriorStairs'}
changes=[];graphs=[];instances=0
# PCG source descriptors change too, so regeneration keeps the replacement art.
graphpaths=['/Game/Art/L2/PCGBuildings/PCG_L2_FacadeEdges','/Game/Art/L2/PCGBuildings/PCG_L2_OpenRoadFences','/Game/Art/L2/Detail/PCG_L2_StairAndFacadeDetail']
for path in graphpaths:
 g=u.load_asset(path);assert g,path;file=r/('Content/'+path.removeprefix('/Game/')+'.uasset');backup=out/(g.get_name()+'.before.uasset')
 if not backup.exists():shutil.copy2(file,backup)
 count=0
 for node in g.nodes:
  st=node.get_settings()
  if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
  sel=st.get_editor_property('mesh_selector_parameters');entries=list(sel.get_editor_property('mesh_entries'))
  for entry in entries:
   desc=entry.get_editor_property('descriptor');m=desc.get_editor_property('static_mesh')
   if not m or not m.get_path_name().startswith('/Engine/BasicShapes/'):continue
   body=desc.get_editor_property('body_instance');assert body.get_editor_property('collision_enabled')==u.CollisionEnabled.NO_COLLISION,path
   new=soil if 'Sphere' in m.get_name() else bollard if 'OpenRoadFences' in path else trim;desc.set_editor_property('static_mesh',new);entry.set_editor_property('descriptor',desc);count+=1
  sel.set_editor_property('mesh_entries',entries)
 if count:assert ae.save_loaded_asset(g,only_if_is_dirty=False)
 graphs.append(dict(path=path,branches=count))
excluded={'DoctorBody','Visual_Doctor','Courtyard','WellWater','L2Town_TerrainExtension','L2Town_Street4','L2Town_Street5','L2Town_Street6','CloudSea','L2_CyanPaintedSky'}
markers=[]
for a in aa:
 label=a.get_actor_label()
 for c in a.get_components_by_class(u.StaticMeshComponent):
  old=c.static_mesh
  if not old or not old.get_path_name().startswith('/Engine/BasicShapes/') or not c.is_visible() or bool(a.get_editor_property('hidden')):continue
  mats=[c.get_material(i) for i in range(c.get_num_materials())]
  if any(m and 'CollisionOnly' in m.get_name() for m in mats) or label in excluded:continue
  if label.startswith('Visual_') or label in ['DoctorBody','ExitMarker']:markers.append(a);continue
  path=old.get_path_name();new=soil if 'Sphere' in path else bollard if label=='PCG_L2_OpenRoadFences' else cloud if label.startswith(('DistantCloud','DistantEcho')) else trim
  if label.startswith(('DistantCloud','DistantEcho')):new=cloud
  if label=='L2Detail_WindowBox':new=u.load_asset('/Game/Art/L2/Quaternius/Meshes/Props/SM_FarmCrate_Empty')
  if isinstance(c,u.InstancedStaticMeshComponent):
   assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION;count=c.get_instance_count();instances+=count;oldbounds=old.get_bounds();newbounds=new.get_bounds();ts=[c.get_instance_transform(i,world_space=False) for i in range(count)];c.set_static_mesh(new)
   # Every generated replacement uses the same 100cm centered bounds as engine primitives.
   assert all(abs(x-50)<.05 for x in newbounds.box_extent.to_tuple()),new.get_name()
   for i,t in enumerate(ts):
    actual=c.get_instance_transform(i,world_space=False);assert all(abs(x-y)<.001 for x,y in zip([*actual.translation.to_tuple(),*actual.scale3d.to_tuple()],[*t.translation.to_tuple(),*t.scale3d.to_tuple()]))
  elif isinstance(a,u.WML2CloudPiece):
   c.set_static_mesh(new)
  else:
   p,_=a.get_actor_bounds(False);s=a.get_actor_scale3d();oldb=old.get_bounds();newb=new.get_bounds();c.set_static_mesh(new);a.set_actor_scale3d(u.Vector(*[s.to_tuple()[i]*oldb.box_extent.to_tuple()[i]/max(newb.box_extent.to_tuple()[i],.001) for i in range(3)]));q,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+p-q,False,False)
  for i in range(c.get_num_materials()):
   if mats:c.set_material(i,mats[min(i,len(mats)-1)])
  changes.append(dict(actor=label,component=c.get_name(),before=path,after=new.get_path_name(),count=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1))
# Set dressing at interaction nodes: retain node actors, flags, radii and world tags.
def center(a,p):
 q,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*p)-q,False,False)
def fit(a,path,p,size,yaw=0,native=False):
 c=a.static_mesh_component;m=u.load_asset(path);assert m,path;c.set_static_mesh(m);a.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False);e=m.get_bounds().box_extent;a.set_actor_scale3d(u.Vector(*[size[i]/max(2*e.to_tuple()[i],.001) for i in range(3)]));center(a,p);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
 if native:
  for i,slot in enumerate(m.static_materials):c.set_material(i,slot.material_interface)
 a.tags=list(a.tags)+[u.Name('L2ExteriorFinal')];return a
added=[]
def add(n,path,p,size,tags,mat=None,yaw=0):
 label='L2Outside_'+n;matches=[a for a in aa if a.get_actor_label()==label];a=matches[0] if matches else sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(label);a.set_folder_path('L2/Art/ExteriorFinal');a.tags=[u.Name(t) for t in tags+['NoCollision']];fit(a,path,p,size,yaw,mat is None)
 if mat:
  for i in range(a.static_mesh_component.get_num_materials()):a.static_mesh_component.set_material(i,mat)
 added.append(label);return a
props='/Game/Art/L2/Quaternius/Meshes/Props/'
for a in markers:
 label=a.get_actor_label();p,_=a.get_actor_bounds(False);x,y,z=p.to_tuple();tags=[str(t) for t in a.tags if str(t) in ['Reality','Memory']]
 if label=='DoctorBody':fit(a,doctor.get_path_name(),(x,y,95),(78,80,190),yaw=180,native=True)
 elif label in ['Visual_Doctor','Visual_WellNote']:
  xx=x-110 if label=='Visual_Doctor' else x;fit(a,props+'SM_BookStand',(xx,y,52),(52,44,104),yaw=180,native=True);add(label+'_Document',props+('SM_Book_7' if label=='Visual_Doctor' else 'SM_Scroll_1'),(xx,y,108),(46,32,10),tags,yaw=180)
 elif label=='Visual_GateL2':fit(a,trim.get_path_name(),(x,y,6),(130,130,12));a.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Stone_Light'))
 elif label=='Visual_RealitySeal':fit(a,props+'SM_Potion_4',(x,y,44),(55,55,88),native=True);add('SealPedestal',bollard.get_path_name(),(x,y,9),(75,75,18),tags,u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Stone_Light'))
 elif label=='Visual_ExitL2':fit(a,'/Game/Art/L2/Quaternius/Meshes/Village/SM_DoorFrame_Flat_WoodDark',(x,y,150),(280,55,300),native=True)
 elif label=='ExitMarker':fit(a,trim.get_path_name(),(x,y,4),(280,80,8));a.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Stone_Light'))
 else:
  ground=z-5;fit(a,dest+'SM_L2OvalMirrorFrame',(x,y,ground+85),(104,8,156));a.static_mesh_component.set_material(0,wood);add(label+'_Glass',dest+'SM_L2OvalMirrorGlass',(x,y,ground+85),(88,.1,140),tags,mirror);add(label+'_Base',trim.get_path_name(),(x,y,ground+7),(115,50,14),tags,wood)
 changes.append(dict(actor=label,after=a.static_mesh_component.static_mesh.get_path_name(),count=1))
# Decorative cloud meshes may change, but cloud actor poses and all route/gameplay data stay exact.
for a in sc.get_all_level_actors():
 if a.get_name() in protected:assert pose(a)==protected[a.get_name()],a.get_actor_label()
assert ed.save_current_level();report=dict(changes=changes,added=added,graphs=graphs,instances=instances,replaced_visuals=sum(x['count'] for x in changes),protected=protected,render_surfaces_retained=sorted(excluded),reload_verified=False);(out/'report.json').write_text(json.dumps(report,indent=2))
assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for a in sc.get_all_level_actors():
 if a.get_name() in protected:assert pose(a)==protected[a.get_name()],a.get_actor_label()
report['reload_verified']=True;(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_EXTERIOR_FINAL_OK')
