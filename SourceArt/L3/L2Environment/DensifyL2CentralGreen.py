"""Dense tree groups on central pharmacy green margins; preserve roads and gameplay."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();r=R;ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
out=R/'SourceArt/L2/CentralGreen';out.mkdir(parents=True,exist_ok=True);backup=R/'Artifacts/L2_before_dense_central_green.umap'
if not backup.exists():backup.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
src=(R/'Scripts/UnifyL2BuildingStyle.py').read_text();exec(src[src.index('def vec'):src.index('actors=list')])
actors=list(sub.get_all_level_actors());protected={a.get_name():signature(a) for a in actors if not a.actor_has_tag('L2DenseCentralGreen')}
src=(R/'Scripts/BuildL2TownLayers.py').read_text();exec(src[src.index('def graph'):src.index('building=volume')]);source=(R/'Scripts/BuildL2PCGBuildings.py').read_text();exec(source[source.index('def rect'):source.index('rng=random.Random')])
# Keep physical house/eave footprints clear, including all backdrop layers.
polys=[]
for name in ['streetfront-report.json','background-town-report.json','front-background-report.json','town-enclosure-report.json','village-infill-report.json']:
 d=json.loads((R/'SourceArt/L2/PCGBuildings'/name).read_text());polys.extend(p['footprint'] for p in d['placements'])
polys.append(rect([190,1760,-920,1220]))
for a in actors:
 if a.get_actor_label().startswith('L2Town_House') and a.get_actor_label().endswith('_Base'):
  p,e=a.get_actor_bounds(False);polys.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
src=(R/'Scripts/BuildL2VegetationPilot.py').read_text();exec(src[src.index('def inside'):src.index('def roomdist')])
def pdist(x,y,poly):return 0 if inside(x,y,poly) else min(dist(x,y,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))
def roomdist(x,y):return min(pdist(x,y,p) for p in polys)
d=json.loads((R/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text());src=(R/'Scripts/BuildL2PCGStreetfront.py').read_text();controls=[];exec(src[src.index('def curve'):src.index('paths=[')])
roads=[]
for name,cp,side,target in d['road_paths']:
 pts=curve(cp);roads.extend((a,b,125 if 'Alley' in name else 225) for a,b in zip(pts,pts[1:]))
for a,b in [((-1770,-650),(-2950,-900)),((470,500),(2500,800)),((-1050,-1600),(-1300,-2500)),((-550,1600),(-250,2400))]:roads.append((a,b,240))
def roaddist(x,y):return min(dist(x,y,a,b)-w for a,b,w in roads)
interactions=[];clouds=[]
for a in actors:
 p=a.get_actor_location()
 if isinstance(a,(u.WMNode,u.PlayerStart)) and p.z<1500:interactions.append((p.x,p.y))
 if isinstance(a,u.WML2CloudPiece) and not a.get_actor_label().startswith('Distant'):
  p,e=a.get_actor_bounds(False)
  if p.z-e.z<1400:clouds.append((p.x,p.y,e.x+180,e.y+180))
def safe(x,y,radius):
 if -1950-radius<x<650+radius and -1750-radius<y<1750+radius:return False
 if roomdist(x,y)<radius+40 or roaddist(x,y)<radius+25:return False
 if any(math.hypot(x-a,y-b)<radius+280 for a,b in interactions):return False
 if any(abs(x-a)<ex+radius and abs(y-b)<ey+radius for a,b,ex,ey in clouds):return False
 return True
terrain=json.loads((R/'SourceArt/L2/VegetationPilot/report.json').read_text());samples=terrain['terrain_samples']
def ground(x,y):
 near=min(samples,key=lambda s:(s[0]-x)**2+(s[1]-y)**2)
 return near[2]+1 if math.hypot(near[0]-x,near[1]-y)<90 else -38
rng=random.Random(202611041);buckets={};records=[];trees=[]
existing=[p['pos'][:2] for p in terrain['plantings'] if 'Tree' in p['mesh']]
def plant(meshpath,x,y,size,mats,kind):
 mesh=u.load_asset(meshpath);b=mesh.get_bounds();sc=u.Vector(size[0]/(2*b.box_extent.x),size[1]/(2*b.box_extent.y),size[2]/(2*b.box_extent.z));yaw=rng.uniform(-180,180);a=math.radians(yaw);ox=b.origin.x*sc.x;oy=b.origin.y*sc.y;z=ground(x,y)
 pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(x-ox*math.cos(a)+oy*math.sin(a),y-ox*math.sin(a)-oy*math.cos(a),z-(b.origin.z-b.box_extent.z)*sc.z),rotation=u.Rotator(yaw=yaw,pitch=0,roll=0),scale=sc);pt.seed=74000+len(records);pt.density=1
 key=(meshpath,tuple(m.get_path_name() for m in mats));buckets.setdefault(key,[mesh,[],mats])[1].append(pt);records.append(dict(kind=kind,pos=[x,y,z],size=size,mesh=meshpath))
# Interleaved quadrants give balanced density around the central building.
quadrants=[[],[],[],[]]
for x in range(-3600,3100,230):
 for y in range(-3500,3500,230):
  xx=x+rng.uniform(-65,65);yy=y+rng.uniform(-65,65)
  quadrants[(0 if xx<-650 else 1)+(0 if yy<0 else 2)].append((xx,yy))
for q in quadrants:rng.shuffle(q)
candidates=[]
for i in range(max(map(len,quadrants))):
 for q in quadrants:
  if i<len(q):candidates.append(q[i])
base='/Game/Art/L2/CentralGreen'
def localmat(mat,name):
 target=base+'/Materials/'+name;m=ae.load_asset(target) if ae.does_asset_exist(target) else ae.duplicate_asset(mat.get_path_name(),target)
 if isinstance(m,u.MaterialInstance):
  parent=m.get_editor_property('parent');pp=target+'_Parent';pm=ae.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(parent.get_path_name(),pp);lib=u.MaterialEditingLibrary;lib.set_material_instance_parent(m,pm);lib.set_material_usage(pm,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(pm,only_if_is_dirty=False)
 ae.save_loaded_asset(m,only_if_is_dirty=False);return m
matsby={}
for i in range(1,4):
 path='/Game/Art/Quaternius/Nature/Meshes/SM_CommonTree_'+str(i);mesh=u.load_asset(path);matsby[path]=[localmat(s.material_interface,'MI_Tree%d_%d'%(i,j)) for j,s in enumerate(mesh.static_materials)]
for x,y in candidates:
 if len(trees)>=64:break
 if any(math.hypot(x-a,y-b)<290 for a,b in trees+existing) or not safe(x,y,180):continue
 width=rng.uniform(340,430);path='/Game/Art/Quaternius/Nature/Meshes/SM_CommonTree_'+str(1+len(trees)%3);plant(path,x,y,(width,width,rng.uniform(650,920)),matsby[path],'Tree');trees.append((x,y))
assert len(trees)>=20,('insufficient safe tree sites',len(trees))
# Shrub groups fill the gaps between tree trunks, away from the clear lanes.
bushmat=u.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Leaves');grassmat=u.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Grass')
for tx,ty in trees:
 for j in range(4):
  a=rng.uniform(0,math.tau);distance=rng.uniform(100,240);x=tx+math.cos(a)*distance;y=ty+math.sin(a)*distance
  if not safe(x,y,65):continue
  bush=j<2;path='/Game/Art/Quaternius/Nature/Meshes/SM_'+('Bush_Common' if bush else 'Fern_1');mesh=u.load_asset(path);mat=bushmat;size=(rng.uniform(100,155),rng.uniform(90,140),rng.uniform(80,125)) if bush else (95,85,65)
  plant(path,x,y,size,[mat]*len(mesh.static_materials),'Bush' if bush else 'Fern')
v=volume('PCG_L2_DenseCentralGreen','L2DenseCentralGreen',graph(base+'/PCG_L2_DenseCentralGreen',list(buckets.values())));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<18:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records))
  assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
  assert {a.get_name():signature(a) for a in sub.get_all_level_actors() if a.get_name() in protected}==protected
  assert ls.save_current_level()
  (out/'report.json').write_text(json.dumps(dict(trees=len(trees),instances=count,shrubs_and_ferns=count-len(trees),records=records,protected=protected,existing_layout_and_collision_preserved=True),indent=2));u.log('L2_DENSE_CENTRAL_GREEN_OK '+str(len(trees))+' trees '+str(count)+' instances')
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
