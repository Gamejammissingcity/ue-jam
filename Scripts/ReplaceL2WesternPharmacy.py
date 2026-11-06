"""Dress the central L2 apothecary with official Quaternius Standard props only."""
import unreal as u,json,shutil,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/WesternPharmacy';out.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);at=u.AssetToolsHelpers.get_asset_tools()
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
backup=out/'before.umap'
if not backup.exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',backup)
base=r/'SourceArt/Quaternius/L2MegaKits/fantasy-props-megakit/Exports';dest='/Game/Art/L2/Quaternius'
imports=['Shelf_Arch','Workbench','BookStand','Cauldron','CandleStick_Triple','Chalice','SmallBottle','Book_7','Scroll_2','Book_Stack_2']
for name in imports:
 path=dest+'/Meshes/Props/SM_'+name
 if not ae.does_asset_exist(path):
  t=u.AssetImportTask();t.filename=str(base/'FBX'/(name+'.fbx'));t.destination_path=dest+'/Meshes/Props';t.destination_name='SM_'+name;t.automated=True;t.save=True
  o=u.FbxImportUI();o.import_mesh=True;o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.automated_import_should_detect_type=False;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;at.import_asset_tasks([t])
 mesh=u.load_asset(path);assert mesh,name
 g=json.loads((base/'glTF'/(name+'.gltf')).read_text());names=[m['name'] for m in g['materials']]
 for i,slot in enumerate(mesh.static_materials):
  sn=str(slot.material_slot_name);mn=next((n for n in names if n.replace('.','_')==sn.replace('.','_')),names[0] if len(names)==1 else None);assert mn,(name,sn)
  matpath=dest+'/Materials/M_Props_'+mn;mat=u.load_asset(matpath)
  if not mat:
   definition=next(m for m in g['materials'] if m['name']==mn);pbr=definition.get('pbrMetallicRoughness',{});mat=at.create_asset('M_Props_'+mn,dest+'/Materials',u.Material,u.MaterialFactoryNew());lib=u.MaterialEditingLibrary
   if 'baseColorTexture' in pbr:
    uri=g['images'][g['textures'][pbr['baseColorTexture']['index']]['source']]['uri'];tp=base/'glTF'/uri;texpath=dest+'/Textures/Props/'+tp.stem;tex=u.load_asset(texpath)
    if not tex:
     task=u.AssetImportTask();task.filename=str(tp);task.destination_path=dest+'/Textures/Props';task.destination_name=tp.stem;task.automated=True;task.save=True;at.import_asset_tasks([task]);tex=u.load_asset(task.imported_object_paths[0])
    expr=lib.create_material_expression(mat,u.MaterialExpressionTextureSample);expr.texture=tex;lib.connect_material_property(expr,'RGB',u.MaterialProperty.MP_BASE_COLOR)
   else:
    expr=lib.create_material_expression(mat,u.MaterialExpressionConstant3Vector);expr.constant=u.LinearColor(*pbr.get('baseColorFactor',[.5,.4,.3,1]));lib.connect_material_property(expr,'',u.MaterialProperty.MP_BASE_COLOR)
   rough=lib.create_material_expression(mat,u.MaterialExpressionConstant);rough.r=.95;lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS);mat.set_editor_property('two_sided',True);lib.recompile_material(mat);ae.save_loaded_asset(mat)
  mesh.set_material(i,mat)
 assert ae.save_loaded_asset(mesh,only_if_is_dirty=False)
actors=list(sc.get_all_level_actors())
def signature(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();d=dict(p=[round(v,4) for v in p.to_tuple()],q=[q.pitch,q.yaw,q.roll],s=[round(v,4) for v in s.to_tuple()],tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision())
 if isinstance(a,u.StaticMeshActor):d.update(mesh=a.static_mesh_component.static_mesh.get_path_name() if a.static_mesh_component.static_mesh else '',materials=[m.get_path_name() if m else '' for m in a.static_mesh_component.get_materials()])
 return d
protected={a.get_name():signature(a) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector,u.Light)) or 'Stair' in a.get_actor_label() or 'Landing' in a.get_actor_label() or a.get_actor_label() in ['L2Art_Interior_ClueDesk','L2Art_Interior_DeliveryRecord','L2Art_Interior_Books','L2Art_Interior_Chair','L2Art_Interior_Bookcase']}
changed=[];added=[]
def fit(a,key,pos,size,yaw=0):
 mesh=u.load_asset(dest+'/Meshes/Props/SM_'+key);assert mesh,key;c=a.static_mesh_component;c.set_static_mesh(mesh);a.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False)
 b=mesh.get_bounds();e=b.box_extent;a.set_actor_scale3d(u.Vector(*[size[i]/max(e.to_tuple()[i]*2,.001) for i in range(3)]));p,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-p,False,False)
 for i,slot in enumerate(mesh.static_materials):c.set_material(i,slot.material_interface)
 c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
 a.tags=list(a.tags)+[u.Name(t) for t in ['L2WesternPharmacy','NoCollision'] if not a.actor_has_tag(t)]
 return a

def replace(label,key,pos,size,yaw=0):
 matches=[a for a in actors if a.get_actor_label()==label];assert len(matches)==1,(label,len(matches));a=matches[0];assert not a.get_actor_enable_collision(),label
 old=signature(a);fit(a,key,pos,size,yaw);changed.append(dict(label=label,before=old,after=signature(a)));return a

def add(name,key,pos,size,yaw=0):
 label='L2Western_'+name;existing=[a for a in actors if a.get_actor_label()==label];a=existing[0] if existing else sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(label);a.set_folder_path('L2/Art/WesternPharmacy');fit(a,key,pos,size,yaw);added.append(dict(label=label,key=key,after=signature(a)));return a
# Full workbench replaces the old stretched drawer submesh. Preserve the service footprint.
replace('L2Art_Interior_Counter','Workbench',(650,-450,55),(240,90,110))
replace('L2Interior_PreparationTable','Workbench',(1060,-550,48),(170,90,96))
replace('L2Interior_DispensaryBack','Shelf_Arch',(650,-830,140),(430,60,280))
replace('L2Interior_DispensarySide','Shelf_Arch',(330,-580,95),(150,65,190),270)
replace('L2Interior_NorthCabinet','Shelf_Arch',(1130,1110,110),(220,65,220),180)
# Replace repeated empty wall cabinets with bottle display shelves facing into the room.
for i,a in enumerate(sorted([a for a in actors if a.get_actor_label()=='L2Art_Interior_Cabinet'],key=lambda a:a.get_actor_location().y)):
 old=signature(a);p,_=a.get_actor_bounds(False);fit(a,'Shelf_Small_Bottles',(p.x,p.y,145),(150,45,90),90);changed.append(dict(label=a.get_actor_label(),before=old,after=signature(a)))
# Bottles stand on the back unit top. Existing decorative stock is reused, no target seals touched.
for i in range(6):replace('L2Interior_BackStock'+str(i),'SmallBottles_1' if i%2==0 else 'Potion_4',(485+i*64,-825,236.4),(45,16,30) if i%2==0 else (24,24,30))
# Pharmacy counter: labelled potion silhouettes, small medicine bottles and a reference book.
add('CounterBottleTray','SmallBottles_1',(650,-420,126),(72,20,32))
add('CounterPharmacopoeia','Book_7',(750,-445,120),(42,32,20),-12)
add('CounterCandelabrum','CandleStick_Triple',(550,-465,143),(34,24,66))
# Preparation station: mixing cauldron, measuring cup and formula scroll, all supported by tabletop.
# Existing preparation bottles keep their current placement.
add('MixingCauldron','Cauldron',(1010,-520,116),(38,38,40))
add('MeasureCup','Chalice',(1115,-520,111),(17,17,30))
add('RecipeScroll','Scroll_2',(1060,-565,102),(38,26,12),8)
# Shelf stock uses self-contained bottle shelves rather than medicine-drawer imagery.
for row,z in enumerate([88,176]):
 for col,x in enumerate([515,650,785]):add('BackBottleShelf_%d_%d'%(row,col),'Shelf_Small_Bottles',(x,-795,z),(110,28,62))
add('NorthBottleShelf','Shelf_Small_Bottles',(1130,1068,125),(175,30,90),180)
add('NorthReferenceBooks','Book_Stack_2',(1080,1100,188),(55,38,28))
add('NorthTincture','Potion_1',(1180,1100,196),(28,28,44))
add('SideBottleShelf','Shelf_Small_Bottles',(370,-580,110),(110,28,62),90)
# Upper reference books remain outside the clue desk and stair arrival area.
add('AtticMedicineBooks','Book_Stack_2',(1500,1080,773),(60,35,26),180)
assert all(signature(a)==protected[a.get_name()] for a in sc.get_all_level_actors() if a.get_name() in protected)
assert ed.save_current_level()
report=dict(source='https://quaternius.com/packs/fantasypropsmegakit.html',edition='Standard CC0',archive_reused=True,sha256=hashlib.sha256((r/'SourceArt/Quaternius/L2MegaKits/fantasy-props-megakit-Standard.zip').read_bytes()).hexdigest(),imports=imports,replaced=changed,added=added,protected=protected,backup=str(backup),reload_verified=False)
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
aa=list(sc.get_all_level_actors());assert all(signature(a)==protected[a.get_name()] for a in aa if a.get_name() in protected)
for rec in added:
 a=next(a for a in aa if a.get_actor_label()==rec['label']);assert signature(a)==rec['after'],rec['label']
report['reload_verified']=True;(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');u.log('L2_WESTERN_PHARMACY_OK replaced=%d added=%d'%(len(changed),len(added)))
