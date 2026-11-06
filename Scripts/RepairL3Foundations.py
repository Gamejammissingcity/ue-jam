"""Replace 50 grey plinths with fitted reused masonry, retire stale windows, trim five roofs."""
import ast,hashlib,json,math,shutil,time,traceback
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FoundationRepair';OUT.mkdir(parents=True,exist_ok=True);TAG='L3_FoundationRepair'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
original=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in original),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in original}
def appearance(a):
 return [(c.get_name(),c.get_editor_property('visible'),c.get_editor_property('cast_shadow')) for c in a.get_components_by_class(u.StaticMeshComponent)]
visual_before={a.get_name():appearance(a) for a in original}
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3FoundationRepair/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Backup differs'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
bylabel={a.get_actor_label():a for a in original};manifest=json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text())
stone=load('/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone');stone_mat=load('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');wood=load('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001');wood_mat=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber')
retired=[];foundations=[];made=[];buckets={0:[],1:[]};trim=[]
def retire(a):
 assert a.actor_has_tag('L3_SetDress') and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,a.get_actor_label()
 a.static_mesh_component.set_visibility(False,False);a.static_mesh_component.set_cast_shadow(False);retired.append(a.get_actor_label())
def stonepoint(world,x,y,z,k,yaw):
 b=stone.get_bounds();angle=math.radians(yaw);ox=b.origin.x*k;oy=b.origin.y*k
 buckets[world].append(u.Transform(location=u.Vector(x-ox*math.cos(angle)+oy*math.sin(angle),y-ox*math.sin(angle)-oy*math.cos(angle),z-b.origin.z*k),rotation=u.Rotator(yaw=yaw),scale=u.Vector(k,k,k)))
for name in manifest['buildings']:
 old=bylabel['L3Art_'+name+'_Plinth'];house=bylabel.get('L3Variety_'+name)
 if house is None:house=bylabel['L3Reuse_'+name]
 assert house.static_mesh_component.get_editor_property('visible'),name
 o,e=house.get_actor_bounds(False);width=e.x*2*.96;depth=e.y*2*.96;top=o.z-e.z+.5;height=40.;k=height/(stone.get_bounds().box_extent.z*2)
 cross=stone.get_bounds().box_extent.x*2*k;length=stone.get_bounds().box_extent.y*2*k
 world=0 if old.actor_has_tag('Reality') else 1
 # Rings stay within the visible house bounds; foundation tops meet the existing house bottom.
 for axis,span in [(0,width),(1,depth)]:
  count=max(1,math.ceil((span-2*cross)/length));usable=span-2*cross
  for side in [-1,1]:
   for j in range(count):
    along=-usable/2+(j+.5)*usable/count
    x=o.x+along if axis==0 else o.x+side*(width-cross)/2
    y=o.y+side*(depth-cross)/2 if axis==0 else o.y+along
    stonepoint(world,x,y,top-height/2,k,90 if axis==0 else 0)
 # Corner blocks close all four corners with the same existing mesh.
 for sx in [-1,1]:
  for sy in [-1,1]:stonepoint(world,o.x+sx*(width-cross)/2,o.y+sy*(depth-cross)/2,top-height/2,k,0)
 retire(old);foundations.append(dict(house=house.get_actor_label(),old=old.get_actor_label(),world=world,center=[o.x,o.y],width=width,depth=depth,top=top,height=height))

# Old window plates belonged to the removed support boxes; the complete replacement houses have windows.
for i in range(5):
 for side in [-220,220]:retire(bylabel['L3Art_M_RoofWindow_%d_%d'%(i,side)])
 retire(bylabel['L3Art_M_RoofCornice_'+str(i)])
 roof=bylabel['Roof_'+str(i)];p=roof.get_actor_location();scale=roof.get_actor_scale3d();width=scale.x*100;depth=scale.y*100;top=p.z+scale.z*50
 wb=wood.get_bounds();k=24/max(wb.box_extent.x*2,wb.box_extent.y*2);beam_length=wb.box_extent.z*2*k
 for axis,span in [(0,width),(1,depth)]:
  count=max(1,math.ceil(span/beam_length));actual=span/count;k2=actual/(wb.box_extent.z*2)
  for side in [-1,1]:
   for j in range(count):
    along=-span/2+(j+.5)*actual
    x=p.x+along if axis==0 else p.x+side*(width/2-12)
    y=p.y+side*(depth/2-12) if axis==0 else p.y+along
    a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(pitch=90,yaw=0 if axis==0 else 90))
    a.set_actor_label('L3Foundation_RoofTrim_%d_%d_%d_%d'%(i,axis,side,j));a.set_folder_path('L3/Art/FoundationRepair/RoofTrim');a.tags=[u.Name(TAG),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False)
    c=a.static_mesh_component;c.set_static_mesh(wood);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
    for slot in range(len(wood.static_materials)):c.set_material(slot,wood_mat)
    a.set_actor_scale3d(u.Vector(k2,k2,k2));o,e=a.get_actor_bounds(False);q=a.get_actor_location();a.set_actor_location(u.Vector(q.x+x-o.x,q.y+y-o.y,q.z+top-14-o.z),False,False);made.append(a);trim.append(a.get_actor_label())

volumes=[]
for world,transforms in buckets.items():
 path='/Game/Art/L3/FoundationRepair/PCG_FittedStoneBases_'+str(world);graph=ae.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',path)
 for node in list(graph.nodes):graph.remove_node(node)
 graph.set_editor_property('is_template',False);graph.set_editor_property('use_hierarchical_generation',False)
 points=[]
 for index,transform in enumerate(transforms):
  point=u.PCGPoint();point.transform=transform;point.seed=110400+index;point.density=1;points.append(point)
 node,settings=graph.add_node_of_type(u.PCGCreatePointsSettings);settings.points_to_create=points;settings.cull_points_outside_volume=False
 spawn,settings=graph.add_node_of_type(u.PCGStaticMeshSpawnerSettings);settings.set_editor_property('execute_on_gpu',False);settings.set_mesh_selector_type(u.PCGMeshSelectorWeighted);selector=settings.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False)
 entry=u.PCGMeshSelectorWeightedEntry();descriptor=entry.get_editor_property('descriptor');descriptor.set_editor_property('static_mesh',stone);descriptor.set_editor_property('override_materials',[stone_mat]*len(stone.static_materials));body=descriptor.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);descriptor.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',descriptor);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);graph.add_edge(node,'Out',spawn,'In');ae.save_loaded_asset(graph)
 a=scene.spawn_actor_from_class(u.PCGVolume,u.Vector());a.set_actor_label('PCG_L3_FittedStoneBases_'+str(world));a.set_folder_path('L3/Art/FoundationRepair/Bases');a.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if world==0 else 'Memory')];a.set_actor_enable_collision(False)
 component=a.get_component_by_class(u.PCGComponent);component.set_graph(graph);component.generate_local(True);made.append(a);volumes.append(a)

expected=sum(map(len,buckets.values()));state={'at':time.monotonic(),'busy':False}
def tick(dt):
 if state['busy'] or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for a in volumes for c in a.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=expected and time.monotonic()-state['at']<150:return
 state['busy']=True
 try:
  assert count==expected,(count,expected)
  assert len(foundations)==50 and len(retired)==65
  assert all(sig(a)==before[a.get_name()] for a in original),'Original gameplay or model properties changed'
  changed=[a.get_actor_label() for a in original if appearance(a)!=visual_before[a.get_name()]];assert set(changed)==set(retired),changed
  instances=sum(c.get_instance_count() for a in original if a.actor_has_tag('L3_L2Environment') for c in a.get_components_by_class(u.InstancedStaticMeshComponent));assert instances==17034
  assert all(not a.get_actor_enable_collision() for a in made)
  assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in made for c in a.get_components_by_class(u.StaticMeshComponent))
  assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value for p,value in protected_maps.items())
  assert ed.save_current_level()
  report=dict(foundations=foundations,retired_visuals=retired,new_actors=len(made),stone_instances=count,wood_trim_pieces=len(trim),old_windows_hidden=10,old_cornices_hidden=5,protected_original_actors=len(original),original_gameplay_and_house_models_unchanged=True,vegetation_instances=instances,protected_maps=protected_maps)
  (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_FOUNDATION_REPAIR_OK')
 except Exception:
  (OUT/'apply-error.txt').write_text(traceback.format_exc());u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
