"""Adapt L2 7c5c180 surface materials and verge/tree distributions to L3. Visual-only."""
import ast,hashlib,json,math,random,shutil
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/L2Environment';TAG='L3_L2Environment'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
assert hasattr(u,'PCGCreatePointsSettings'),'Enable PCG plugin before applying'
original=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in original),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in original};(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3L2Environment/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Existing backup differs'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
stone=load('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');meadow=load('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow')
cube=load('/Engine/BasicShapes/Cube');rng=random.Random(20261111);made=[];surfaces=[];ground_count=0;strips=0;retired=[]
base_names=('R0_OldStreet','R1_Fountain','R2_Terrace','R3_CanalCourt','R4_UpperDeck','R5_TownCenter','M1_Hub','M4_CanalInner','F1_Archive','MF_FinalCourt')
prefixes=('OldStreet_','TerraceReturn_','AlleyEntry_','WrongAlley_','LoopAlley_','LoopHome_','AlleyToRoof_','RoofApproach_')
def newactor(label,world,folder):
 a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L3L2_'+label);a.set_folder_path('L3/Art/L2Environment/'+folder)
 a.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if world==0 else 'Memory')];a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_profile_name('NoCollision');made.append(a);return a

def surface_actor(label,s,size,center,mat):
 a=newactor(label,s['world'],'Ground');c=a.static_mesh_component;c.set_static_mesh(cube);c.set_material(0,mat);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 a.set_actor_scale3d(u.Vector(*(v/100 for v in size)));a.set_actor_rotation(u.Rotator(yaw=s['yaw']),False);a.set_actor_location(u.Vector(*center),False,False);return a

for a in original:
 label=a.get_actor_label();isground=label in base_names or label.startswith(prefixes);quay=label.startswith(('L3Art_R_LowerQuay','L3Art_M_LowerQuay'))
 if not isground and not quay:continue
 c=a.get_component_by_class(u.StaticMeshComponent);assert c and c.static_mesh==cube,label
 p=a.get_actor_location();sc=a.get_actor_scale3d();yaw=a.get_actor_rotation().yaw;world=0 if label.startswith(('R','OldStreet','TerraceReturn','L3Art_R')) else 1
 s=dict(label=label,x=p.x,y=p.y,z=p.z+sc.z*50+.6,length=sc.x*100,width=sc.y*100,yaw=yaw,world=world,quay=quay,indoor=label=='F1_Archive')
 surfaces.append(s)
 surface_actor('Surface_'+label,s,(s['length'],s['width'],sc.z*100),(p.x,p.y,p.z+.4),meadow if quay else stone);ground_count+=1
 c.set_visibility(False,False);c.set_cast_shadow(False);retired.append(label)
 if not s['indoor'] and not quay:
  band=min(170,s['width']*.2)
  for side in [-1,1]:
   offset=side*(s['width']/2-band/2);angle=math.radians(yaw)
   surface_actor('Meadow_'+label+str(side),s,(s['length'],band,1),(p.x-math.sin(angle)*offset,p.y+math.cos(angle)*offset,s['z']),meadow);strips+=1
assert ground_count>20

# Existing art footprints and interactions are exclusions, not new collision geometry.
rooms=[];interactions=[]
for a in original:
 label=a.get_actor_label();p=a.get_actor_location()
 if label.startswith('L3Reuse_') and (label in ['L3Reuse_'+n for n in json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text())['buildings']] or label.startswith('L3Reuse_M_RoofBuilding_')):
  o,e=a.get_actor_bounds(False);rooms.append((o.x-e.x-35,o.x+e.x+35,o.y-e.y-35,o.y+e.y+35,o.z-e.z,o.z+e.z))
 if isinstance(a,(u.WMNode,u.PlayerStart)) or (a.get_class().get_name()=='WML3Block' and a.get_editor_property('target')):
  interactions.append((p.x,p.y,p.z))

def local(s,x,y):
 a=math.radians(s['yaw']);dx=x-s['x'];dy=y-s['y'];return dx*math.cos(a)+dy*math.sin(a),-dx*math.sin(a)+dy*math.cos(a)
def xy(s,x,y):
 a=math.radians(s['yaw']);return s['x']+x*math.cos(a)-y*math.sin(a),s['y']+x*math.sin(a)+y*math.cos(a)
def safe(s,x,y,radius,height):
 lx,ly=local(s,x,y)
 if abs(lx)+radius>s['length']/2-8 or abs(ly)+radius>s['width']/2-8:return False
 if any(math.hypot(x-a,y-b)<260+radius and s['z']-100<z<s['z']+height+180 for a,b,z in interactions):return False
 if any(x1-radius<x<x2+radius and y1-radius<y<y2+radius and z1<s['z']+height and z2>s['z'] for x1,x2,y1,y2,z1,z2 in rooms):return False
 # Preserve 220 cm road centers; narrow alleys preserve at least 140 cm.
 if not s['quay']:
  clear=70 if 'Alley' in s['label'] else 110
  if s['length']>s['width']*1.5 and abs(ly)<clear+radius:return False
  if max(s['length'],s['width'])>1400 and min(abs(lx),abs(ly))<110+radius:return False
 for other in surfaces:
  if other is s or other['world']!=s['world'] or not s['z']+20<other['z']<s['z']+height:continue
  ox,oy=local(other,x,y)
  if abs(ox)<other['length']/2+radius and abs(oy)<other['width']/2+radius:return False
 return True

assets=[('ShortGrass','Grass_Common_Short','Grass',(85,110,45)),('TallGrass','Grass_Common_Tall','Grass',(75,95,80)),('Clover','Clover_2','Grass',(60,65,18)),('Flowers','Flower_3_Group','Flowers',(65,65,40)),('Fern','Fern_1','Leaves',(75,70,45)),('Bush','Bush_Common','Leaves',(170,145,105)),('Rock','Rock_Medium_1','Rocks',(180,145,95)),('Pebble','Pebble_Round_2','PathRocks',(42,33,15))]
infos={kind:(load('/Game/Art/Quaternius/Nature/Meshes/SM_'+name),[load('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_'+mat)],size) for kind,name,mat,size in assets}
for i in range(1,4):
 mesh=load('/Game/Art/Quaternius/Nature/Meshes/SM_CommonTree_'+str(i));infos['Tree'+str(i)]=(mesh,[load('/Game/Art/L2/CentralGreen/Materials/MI_Tree%d_%d'%(i,j)) for j in range(len(mesh.static_materials))],None)
buckets={};records=[];occupied=set();clusters=0;tree_sites=[]
def plant(kind,s,x,y,size):
 radius=math.hypot(size[0],size[1])/2
 if not safe(s,x,y,radius,size[2]):return False
 cell=(s['world'],round(s['z']/30),round(x/32),round(y/32))
 if cell in occupied:return False
 occupied.add(cell);mesh,mats,_=infos[kind];b=mesh.get_bounds();scale=u.Vector(size[0]/(2*b.box_extent.x),size[1]/(2*b.box_extent.y),size[2]/(2*b.box_extent.z));yaw=rng.uniform(-180,180);angle=math.radians(yaw);ox=b.origin.x*scale.x;oy=b.origin.y*scale.y
 transform=u.Transform(location=u.Vector(x-ox*math.cos(angle)+oy*math.sin(angle),y-ox*math.sin(angle)-oy*math.cos(angle),s['z']+1-(b.origin.z-b.box_extent.z)*scale.z),rotation=u.Rotator(yaw=yaw),scale=scale)
 buckets.setdefault((s['world'],kind),[]).append(transform);records.append(dict(kind=kind,x=x,y=y,z=s['z']+1,size=size,world=s['world'],surface=s['label']))
 return True
for s in surfaces:
 if s['indoor']:continue
 # Cluster centers follow the surface edges with the same 180-300 cm spacing as L2.
 for axis in [0,1]:
  length=s['length'] if axis==0 else s['width'];width=s['width'] if axis==0 else s['length']
  if axis==1 and s['length']<500:continue
  at=-length/2+80
  while at<length/2-60:
   for side in [-1,1]:
    if rng.random()<.12:continue
    edge=side*(width/2-rng.uniform(70,min(220,max(75,width/3))))
    kinds=['ShortGrass']*10+['TallGrass']*5+['Clover']*3+['Pebble']*5
    if rng.random()<.55:kinds+=['Flowers']*3
    if rng.random()<.25:kinds+=['Fern']
    if rng.random()<.30:kinds+=['Bush']
    if rng.random()<.45:kinds+=['Rock']
    clusters+=1
    for kind in kinds:
     lx,ly=(at+rng.uniform(-160,160),edge+rng.uniform(-135,135)) if axis==0 else (edge+rng.uniform(-135,135),at+rng.uniform(-160,160))
     x,y=xy(s,lx,ly);factor=rng.uniform(.85,1.45);plant(kind,s,x,y,tuple(v*factor for v in infos[kind][2]))
   at+=rng.uniform(180,300)
 # Tree groups use L2's 230 cm jittered candidate grid, 290 cm spacing and original size range.
 if min(s['length'],s['width'])<600 or s['z']>400:continue
 sites=[]
 for x in range(-int(s['length']/2)+220,int(s['length']/2)-180,230):
  for y in range(-int(s['width']/2)+220,int(s['width']/2)-180,230):sites.append(xy(s,x+rng.uniform(-65,65),y+rng.uniform(-65,65)))
 rng.shuffle(sites);limit=5 if s['quay'] else 4;placed=0
 for x,y in sites:
  if placed>=limit:break
  if any(w==s['world'] and math.hypot(x-a,y-b)<290 for a,b,w in tree_sites):continue
  width=rng.uniform(340,430);kind='Tree'+str(1+len(tree_sites)%3)
  if plant(kind,s,x,y,(width,width,rng.uniform(650,920))):
   placed+=1;tree_sites.append((x,y,s['world']))
   for j in range(4):
    angle=rng.uniform(0,math.tau);dist=rng.uniform(100,240);k='Bush' if j<2 else 'Fern';plant(k,s,x+math.cos(angle)*dist,y+math.sin(angle)*dist,infos[k][2])

# The same persistent CPU PCG instance pipeline used by the L2 branch.
ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
volumes=[]
for world in [0,1]:
 path='/Game/Art/L3/Environment/PCG_L3_L2Environment_'+str(world)
 graph=ae.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',path)
 assert graph
 for node in list(graph.nodes):graph.remove_node(node)
 graph.set_editor_property('is_template',False);graph.set_editor_property('use_hierarchical_generation',False)
 for (w,kind),transforms in buckets.items():
  if w!=world:continue
  mesh,mats,_=infos[kind];points=[]
  for index,transform in enumerate(transforms):
   point=u.PCGPoint();point.transform=transform;point.density=1;point.seed=20261111+index;points.append(point)
  node,settings=graph.add_node_of_type(u.PCGCreatePointsSettings);settings.points_to_create=points;settings.cull_points_outside_volume=False
  spawn,settings=graph.add_node_of_type(u.PCGStaticMeshSpawnerSettings);settings.set_editor_property('execute_on_gpu',False);settings.set_mesh_selector_type(u.PCGMeshSelectorWeighted)
  selector=settings.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False)
  entry=u.PCGMeshSelectorWeightedEntry();descriptor=entry.get_editor_property('descriptor');descriptor.set_editor_property('static_mesh',mesh);descriptor.set_editor_property('override_materials',[mats[min(i,len(mats)-1)] for i in range(len(mesh.static_materials))])
  body=descriptor.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);descriptor.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',descriptor);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);graph.add_edge(node,'Out',spawn,'In')
 ae.save_loaded_asset(graph)
 volume=scene.spawn_actor_from_class(u.PCGVolume,u.Vector());volume.set_actor_label('PCG_L3_L2Environment_'+str(world));volume.set_folder_path('L3/Art/L2Environment/Vegetation')
 volume.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if world==0 else 'Memory')];volume.set_actor_enable_collision(False)
 component=volume.get_component_by_class(u.PCGComponent);component.set_graph(graph);component.generate_local(True);made.append(volume);volumes.append(volume)
assert records and len(tree_sites)>5,(len(records),len(tree_sites))
assert all(sig(a)==before[a.get_name()] for a in original),'Original gameplay properties changed'
assert all(not a.get_actor_enable_collision() for a in made)
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in protected_maps.items())
def finish():
 assert ed.save_current_level()
 counts={kind:sum(1 for record in records if record['kind']==kind) for kind in infos}
 report=dict(source_branch='delivery/l2-cloud-20261028',source_commit='7c5c180',ground_surfaces=ground_count,meadow_strips=strips,clusters=clusters,trees=len(tree_sites),instances=len(records),asset_counts=counts,new_actors=len(made),protected_original_actors=len(original),original_gameplay_unchanged=True,protected_maps=protected_maps,retired_visuals=retired,clear_lane_cm=220,alley_clear_lane_cm=140,interaction_buffer_cm=260,records=records)
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_L2_ENVIRONMENT_OK '+str(counts))

import time,traceback
state={'at':time.monotonic(),'busy':False}
def tick(dt):
 if state['busy'] or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for volume in volumes for c in volume.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<150:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records))
  assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for volume in volumes for c in volume.get_components_by_class(u.InstancedStaticMeshComponent))
  finish()
 except Exception:
  (OUT/'apply-error.txt').write_text(traceback.format_exc());u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
