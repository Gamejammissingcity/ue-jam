import unreal as u,json,math,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/UserPack';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');actors=list(sub.get_all_level_actors());data=json.loads((out/'import.json').read_text());at=u.AssetToolsHelpers.get_asset_tools()
if not (out/'before-integration.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before-integration.umap')
def sig(a):return [list(a.get_actor_location().to_tuple()),list(a.get_actor_scale3d().to_tuple()),[a.get_actor_rotation().pitch,a.get_actor_rotation().yaw,a.get_actor_rotation().roll],a.get_actor_enable_collision()]
protected={a.get_name():sig(a) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector))}
# Use supplied well atlas and switch-sign texture; other parts retain the town's wood/iron palette.
mats={}
for file,name in [('未命名.png','WellAtlas'),('SIGN.png','SwitchSign')]:
 t=u.AssetImportTask();t.filename=str(out/file);t.destination_path='/Game/Art/L2/UserPack/Textures';t.destination_name='T_'+name;t.automated=True;t.save=True;t.replace_existing=True;at.import_asset_tasks([t]);tex=u.load_asset(t.imported_object_paths[0]);path='/Game/Art/L2/UserPack/Materials/M_'+name;m=u.load_asset(path) or at.create_asset('M_'+name,'/Game/Art/L2/UserPack/Materials',u.Material,u.MaterialFactoryNew());lib=u.MaterialEditingLibrary;lib.delete_all_material_expressions(m);e=lib.create_material_expression(m,u.MaterialExpressionTextureSample);e.texture=tex;lib.connect_material_property(e,'RGB',u.MaterialProperty.MP_BASE_COLOR);v=lib.create_material_expression(m,u.MaterialExpressionConstant);v.r=.9;lib.connect_material_property(v,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m);mats[name]=m
wood=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood');iron=u.load_asset('/Game/Art/L2/Materials/M_L2_Iron');hidden=u.load_asset('/Game/Art/L2/Detail/Pharmacy/M_Pharmacy_CollisionOnly');created=[];replaced=[]
def spawn(label,mesh,pos,scale=(1,1,1),yaw=0,mat=None):
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(yaw=yaw));a.set_actor_label(label);a.tags=[u.Name('L2UserPackArt'),u.Name('Reality'),u.Name('NoCollision')];a.set_folder_path('L2/Art/UserPack');c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False);a.set_actor_scale3d(u.Vector(*scale))
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,mat)
 created.append(a);return a
for a in actors:
 label=a.get_actor_label()
 if label.startswith(('L2Art_WellMasonry','L2Art_LeverPedestal','L2Art_LeverHandle','L2Art_LeverGrip')) or (label.startswith('L2Interior_Stair') and label[len('L2Interior_Stair'):].isdigit()):
  for c in a.get_components_by_class(u.StaticMeshComponent):
   for i in range(max(1,c.get_num_materials())):c.set_material(i,hidden)
  if a.actor_has_tag('L2LeverHandle'):a.tags=[t for t in a.tags if str(t)!='L2LeverHandle']
  replaced.append(label)
# Both well parts retain their shared authored coordinates.
well=[d for d in data if d['group']=='Well'];lo=min(d['origin'][2]-d['extent'][2] for d in well);s=400/max(2*d['extent'][0] for d in well)
for i,d in enumerate(well):spawn('L2Pack_Well_%d'%i,u.load_asset(d['path']),(-1200,850,-45-lo*s),(s,s,s),mat=mats['WellAtlas'])
base=next(d for d in data if d['path'].split('/')[-1].startswith('SwitchMain.'));handle=next(d for d in data if d['path'].split('/')[-1].startswith('SwitchHandle.'))
a=spawn('L2Pack_LeverBase',u.load_asset(base['path']),(-650,550,95),(4,4,4),90,iron)
h=spawn('L2Pack_LeverHandle',u.load_asset(handle['path']),(-650,550,95),(4,4,4),0,wood);h.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE);h.set_actor_rotation(u.Rotator(yaw=90),False);h.tags=list(h.tags)+[u.Name('L2LeverHandle'),u.Name('L2UserPackLever')]
# The existing 27 stair collision volumes remain authoritative.
mesh=u.load_asset('/Game/Art/L2/UserPack/Stairs/SM_L2AuthoredTreads27');assert mesh,'Run ApplyL2AlignedStairs.py first';a=spawn('L2Pack_InteriorStairs',mesh,(1430,-770,0),(1,1,1),180,wood)
assert {a.get_name():sig(a) for a in actors if a.get_name() in protected}==protected
assert ls.save_current_level();(out/'integration.json').write_text(json.dumps(dict(created=[a.get_actor_label() for a in created],replaced=replaced,protected=protected,gameplay_unchanged=True),indent=2));u.log('L2_USERPACK_INTEGRATION_OK')
