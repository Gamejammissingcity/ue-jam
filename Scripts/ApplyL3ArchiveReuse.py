"""Replace archive visual proxies with L2 furniture/modules. Preserve all gameplay and collisions."""
import ast,hashlib,json,math,random,shutil
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveReuse';TAG='L3_ArchiveReuse';rng=random.Random(20261104)
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
original=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in original),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in original}
def appearance(a):return [(c.get_name(),c.get_editor_property('visible'),c.get_editor_property('cast_shadow')) for c in a.get_components_by_class(u.StaticMeshComponent)]
visual_before={a.get_name():appearance(a) for a in original};(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3ArchiveReuse/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Backup differs'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
bylabel={a.get_actor_label():a for a in original};base='/Game/Art/L2/Quaternius/Meshes/'
mesh={k:load(base+folder+'/'+name) for k,folder,name in [('case','Props','SM_Bookcase_2'),('book','Props','SM_Book_5'),('stack','Props','SM_Book_Stack_1'),('table','Props','SM_Table_Large'),('workbench','Props','SM_Workbench_Drawers'),('bench','Props','SM_Bench'),('scroll','Props','SM_Scroll_1'),('wall','Village','SM_Wall_Plaster_Straight'),('windowwall','Village','SM_Wall_Plaster_Window_Wide_Flat'),('floor','Village','SM_Floor_WoodDark'),('roof','Village','SM_Roof_RoundTiles_6x8')]}
mesh['post']=load('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001');mesh['oldshop']=load('/Game/Art/L1/Meshes/StructureRepair/SM_CC0_House_1');mesh['newshop']=load('/Game/Art/L1/Meshes/StructureRepair/SM_CC0_Inn');mesh['cube']=load('/Engine/BasicShapes/Cube')
matroot='/Game/Art/L3/ArchiveReuse/Materials';parent=load('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure')
def material(name,texture,tint=(1,1,1)):
 path=matroot+'/'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,matroot,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(m,parent);lib.set_material_instance_texture_parameter_value(m,'BaseTexture',load(texture));lib.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(*tint,1));lib.update_material_instance(m);assert ae.save_loaded_asset(m);return m
wood=material('MI_Wood','/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Furniture_BaseColor');metal=material('MI_Metal','/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Metal_BaseColor');paper=material('MI_Paper','/Game/Art/L2/Quaternius/Textures/Props/T_Page_Noise')
bookmats=[material('MI_Books_'+name,'/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Props_BaseColor',tint) for name,tint in [('Sage',(.72,1,.82)),('Rose',(1,.72,.70)),('Ochre',(1,.91,.62))]]
palette={k:load('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_'+k) for k in ['Wood_Light','Wood','Plaster','RoofTiles_Red','Stone_Dark','Stone_Light','Windows']};roofmat=load('/Game/Art/L2/BuildingStyle/Colors/MI_Sage_RoofTiles_Red');plainwood=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber');river=load('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Mirror')
made=[];records=[];retired=[]
def retire(a):
 c=a.get_component_by_class(u.StaticMeshComponent);assert c
 assert a.actor_has_tag('L3_SetDress') or a.get_actor_label() in ['MapTable','MapRiver','MapBridge','MapOldShop','MapNewShop']
 c.set_visibility(False,False);c.set_cast_shadow(False);retired.append(a.get_actor_label())
def add(name,key,center,bottom,k=1,yaw=0,category='Furniture',override=None,bookstyle=0,size=None):
 m=mesh[key];a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw));a.set_actor_label('L3Archive_'+name);a.set_folder_path('L3/Art/ArchiveReuse/'+category);a.tags=[u.Name(TAG),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False)
 c=a.static_mesh_component;c.set_static_mesh(m);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i in range(len(m.static_materials)):
  source=m.get_material(i);assert source,(key,i);n=source.get_name().lower();material=override
  if material is None:
   if 'trim_furniture' in n:material=wood
   elif 'trim_metal' in n:material=metal
   elif 'page' in n:material=paper
   elif 'trim_props' in n:material=bookmats[bookstyle%3]
   elif 'roundtiles' in n or 'rooftiles' in n:material=roofmat
   elif 'plaster' in n:material=palette['Plaster']
   elif 'woodtrim' in n:material=palette['Wood_Light']
   elif 'brick' in n:material=palette['Stone_Light']
   elif any(n.endswith('_'+key.lower()) for key in palette):material=next(palette[key] for key in palette if n.endswith('_'+key.lower()))
   else:material=source
  if key in ('oldshop','newshop'):
   slotname=str(m.static_materials[i].get_editor_property('imported_material_slot_name'))
   role=next((name for name in ['Wood_Light','Wood','Stone_Dark','Stone_Light','Windows','Plaster','RoofTiles_Red'] if slotname.startswith(name)), 'RoofTiles_Red' if 'Roof' in slotname else 'Plaster')
   material=load('/Game/Art/L2/BuildingStyle/Colors/MI_'+('Mist' if key=='newshop' else 'Ivory')+'_'+role)
  c.set_material(i,material)
 if size:
  b=m.get_bounds().box_extent*2;a.set_actor_scale3d(u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z))
 else:a.set_actor_scale3d(u.Vector(k,k,k))
 o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+center[0]-o.x,p.y+center[1]-o.y,p.z+bottom-o.z+e.z),False,False)
 made.append(a);records.append(dict(actor=a.get_actor_label(),mesh=m.get_path_name(),category=category,position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d())));return a

# Keep all old doors/side gaps open. Wall segments retain the old panel footprints.
for name in ['Archive_BackWall','Archive_SideNorth20330','Archive_SideSouth20330','Archive_SideNorth23670','Archive_SideSouth23670']:
 old=bylabel['L3Art_'+name];p=old.get_actor_location();s=old.get_actor_scale3d()*100;side=s.x<s.y;length=s.y if side else s.x;count=math.ceil(length/420)
 for i in range(count):
  key='windowwall' if (i%3==1 or count==1) else 'wall';along=-length/2+(i+.5)*length/count;center=(p.x,p.y+along) if side else (p.x+along,p.y)
  add(name+'_'+str(i),key,center,p.z-s.z/2,yaw=90 if side else 0,category='Shell',size=(length/count,60,700))
 retire(old)
for x in [20450,23550]:
 old=bylabel['L3Art_Archive_RoofStrip'+str(x)];p=old.get_actor_location();length=2400;count=6;k=length/count/(mesh['roof'].get_bounds().box_extent.y*2)
 for i in range(count):add('Roof_'+str(x)+'_'+str(i),'roof',(x,3000+(i+.5)*length/count),3035,k,category='Shell')
 retire(old)

# Shelf support planes come from the original glTF, not guessed book heights.
levels=[p['normalized'] for p in json.loads((OUT/'bookcase-shelves.json').read_text())['top_planes'] if p['area']>.2 and p['normalized']<.9]
assert len(levels)==5,levels
for index,x in enumerate([20700,21300,22900,23500]):
 old=bylabel['L3Art_Archive_Bookcase'+str(x)];b=mesh['case'].get_bounds().box_extent*2;k=min(420/b.x,160/b.y,540/b.z)
 case=add('Bookcase_'+str(x),'case',(x,5160),2200,k,yaw=180);o,e=case.get_actor_bounds(False);height=e.z*2
 for row,level in enumerate(levels):
  for col in range(3):
   size=2.6;center=(o.x+(col-1)*94,o.y-3);stack=add('Books_%d_%d_%d'%(x,row,col),'stack',center,2200+height*level+.5,size,yaw=rng.uniform(-5,5),bookstyle=index+row+col)
   if col==1 and row%2==0:
    bo,be=stack.get_actor_bounds(False);add('LooseBook_%d_%d'%(x,row),'book',(bo.x+2,bo.y-1),bo.z+be.z+.3,2.6,yaw=8,bookstyle=index+row+1)
 # Original case, twelve shelves and sixty coloured book blocks become invisible visual history.
 retire(old)
 for a in original:
  if a.get_actor_label().startswith(('L3Art_Shelf'+str(x)+'_','L3Art_Book'+str(x)+'_')):retire(a)
for x in [21520,22480]:
 old=bylabel['L3Art_ReadingBench'+str(x)];p=old.get_actor_location();b=mesh['bench'].get_bounds().box_extent*2;add('ReadingBench_'+str(x),'bench',(p.x,p.y),2200,min(340/b.x,100/b.y,80/b.z));retire(old)

# Evidence desk locations and native evidence IDs stay fixed.
for index,x in enumerate([21700,22300],1):
 desk=add('EvidenceDesk_'+str(index),'table',(x,4140),2200,240/(mesh['table'].get_bounds().box_extent.x*2));o,e=desk.get_actor_bounds(False);top=o.z+e.z
 add('EvidenceScroll_'+str(index),'scroll',(x-15,4130),top+.6,3.3,yaw=-6 if index==1 else 6,bookstyle=index)
 add('EvidenceBooks_'+str(index),'stack',(x+70,4160),top+.6,1.2,yaw=9,bookstyle=index)
 for a in original:
  if a.get_actor_label().startswith('L3Art_EvidenceL'+str(index)+'_'):retire(a)

# The original 13m map-table collision slab stays intact. Reuse timber floor modules for a low relief display.
old=bylabel['MapTable'];p=old.get_actor_location();s=old.get_actor_scale3d()*100;top=p.z+s.z/2
for ix in range(7):
 for iy in range(4):add('MapDeck_%d_%d'%(ix,iy),'floor',(22000-650+(ix+.5)*1300/7,5000-325+(iy+.5)*650/4),top-14,category='Map',override=plainwood,size=(1300/7,650/4,14))
retire(old)
postheight=mesh['post'].get_bounds().box_extent.z*2
for x in [21450,22000,22550]:
 for y in [4750,5000,5250]:add('MapSupport_%d_%d'%(x,y),'post',(x,y),2200,(top-14-2200)/postheight,category='Map',override=plainwood)
for x in [21550,22450]:retire(bylabel['L3Art_MapTableLeg'+str(x)])
add('MapRiver','cube',(22000,5000),2272.5,category='Map',override=river,size=(90,600,15));retire(bylabel['MapRiver'])
for i in range(12):add('MapBridge_'+str(i),'floor',(21550+(i+.5)*75,5000),2280,category='Map',override=load('/Game/Art/L1/Materials/StructureRepair/MI_Inn_Wood'),size=(75,80,40))
retire(bylabel['MapBridge'])
for name,key,x in [('MapOldShop','oldshop',21600),('MapNewShop','newshop',22400)]:
 b=mesh[key].get_bounds().box_extent*2;k=min(140/b.x,140/b.y,100/b.z);add(name+'_Plinth','floor',(x,4800),top+.5,category='Map',override=plainwood,size=(140,140,39.5));add(name,key,(x,4800),2290,k,category='Map');retire(bylabel[name])
# The map-reading desk rests on that existing raised display surface, avoiding half-buried furniture.
b=mesh['workbench'].get_bounds().box_extent*2;k=min(150/b.x,90/b.y,100/b.z);lectern=add('ArchiveMapDesk','workbench',(22000,4760),top,k,category='Map');o,e=lectern.get_actor_bounds(False)
add('ArchiveMapScroll','scroll',(22000,4760),o.z+e.z+.6,4.6,category='Map',bookstyle=2)
for a in original:
 if a.get_actor_label().startswith('L3Art_ArchiveMap_'):retire(a)
assert len(retired)==109,(len(retired),retired)
assert all(sig(a)==before[a.get_name()] for a in original),'Original gameplay or mesh properties changed'
changed=[a.get_actor_label() for a in original if appearance(a)!=visual_before[a.get_name()]];assert set(changed)==set(retired),changed
assert all(not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in made)
for tag,expected in [('L3_L2Environment',17034),('L3_FoundationRepair',2254)]:
 count=sum(c.get_instance_count() for a in original if a.actor_has_tag(tag) for c in a.get_components_by_class(u.InstancedStaticMeshComponent));assert count==expected,(tag,count)
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value for p,value in protected_maps.items())
assert ed.save_current_level()
report=dict(new_actors=len(made),source_commit='7c5c180',retired_visuals=retired,bookcases=4,book_stacks=62,shelf_levels=levels,wall_and_roof_modules=sum(record['category']=='Shell' for record in records),protected_original_actors=len(original),original_gameplay_unchanged=True,vegetation_instances=17034,foundation_instances=2254,protected_maps=protected_maps,actors=records)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_ARCHIVE_REUSE_OK '+str(len(made)))
