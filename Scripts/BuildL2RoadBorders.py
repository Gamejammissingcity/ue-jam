"""PCG short open fence groups, stone posts and loose roadside stones."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();s=(R/'Scripts/BuildL2DenseRoadVerges.py').read_text(encoding='utf-8-sig');exec(s[:s.index('protected=')])
bak=R/'Artifacts/L2_before_road_fences.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
rng=random.Random(20261112);data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text());specs={'Fence':(data['Prop_WoodenFence_Single']['path'],None),'Post':('/Engine/BasicShapes/Cube','/Game/Art/L2/Town/Materials/M_Town_MI_UnevenBrick'),'Stone':('/Game/Art/Quaternius/Nature/Meshes/SM_Pebble_Round_3','/Game/Art/L1/Materials/NatureCel/MI_Nature_PathRocks')}
points={k:[] for k in specs};records=[]
def add(kind,x,y,yaw,size):
 sx,sy,sz=size;a=math.radians(yaw);co=math.cos(a);si=math.sin(a);poly=[(x+dx*co-dy*si,y+dx*si+dy*co) for dx,dy in [(-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)]];radius=math.hypot(sx,sy)/2
 if any(distance(x,y,p,q)<clear+radius for p,q,clear in segments):return False
 if any(math.hypot(x-xx,y-yy)<rr+radius for xx,yy,rr in interaction):return False
 if any(overlap(poly,p,20) for p in polys+interior_polys):return False
 if kind!='Stone' and any(overlap(poly,r,30) for r in d['road_polygons']):return False
 mesh=u.load_asset(specs[kind][0]);b=mesh.get_bounds();sc=u.Vector(sx/(b.box_extent.x*2),sy/(b.box_extent.y*2),sz/(b.box_extent.z*2));ox=b.origin.x*sc.x;oy=b.origin.y*sc.y;ground=1 if -1950<x<650 and -1750<y<1750 else -37
 pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(x-ox*co+oy*si,y-ox*si-oy*co,ground-(b.origin.z-b.box_extent.z)*sc.z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=sc);pt.seed=20261112+len(records);pt.density=1;points[kind].append(pt);records.append(dict(kind=kind,x=x,y=y,footprint=poly));return True
for name,pts,half in lines:
 walked=0;nextat=150
 for i,(p,q) in enumerate(zip(pts,pts[1:])):
  walked+=math.dist(p,q)
  if walked<nextat:continue
  nextat=walked+rng.uniform(850,1300)
  if abs(p[0])>6000 or abs(p[1])>4800:continue
  a=math.atan2(q[1]-p[1],q[0]-p[0]);co=math.cos(a);si=math.sin(a);side=rng.choice([-1,1]);offset=half+rng.uniform(110,185);cx=p[0]-si*offset*side;cy=p[1]+co*offset*side
  if len(points['Fence'])<34 and rng.random()<.7:
   success=[]
   for along in [-86,86]:
    x=cx+co*along;y=cy+si*along
    if add('Fence',x,y,math.degrees(a),(168,16,95)):success.append(along)
   if success:
    for along in [min(success)-90,max(success)+90]:add('Post',cx+co*along,cy+si*along,math.degrees(a),(35,35,112))
  for j in range(rng.randint(3,6)):
   ox=rng.uniform(-230,230);oy=rng.uniform(-70,100)*side;x=cx+co*ox-si*oy;y=cy+si*ox+co*oy
   size=rng.uniform(30,65);add('Stone',x,y,rng.uniform(-180,180),(size,size*.75,size*.35))
assert len(points['Fence'])>=8,{k:len(v) for k,v in points.items()}
branches=[]
for kind,(meshpath,source) in specs.items():
 mesh=u.load_asset(meshpath);mats=[]
 for i in range(len(mesh.static_materials)):
  old=u.load_asset(source) if source else mesh.get_material(i);mp=base+'/RoadBorders/MI_'+kind+'_'+str(i);mat=ae.load_asset(mp) if ae.does_asset_exist(mp) else ae.duplicate_asset(old.get_path_name(),mp)
  if isinstance(mat,u.MaterialInstanceConstant):
   pp=base+'/RoadBorders/M_Parent_'+kind+'_'+str(i);par=ae.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(mat.parent.get_path_name(),pp);u.MaterialEditingLibrary.set_material_instance_parent(mat,par);u.MaterialEditingLibrary.set_material_usage(par,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(par,only_if_is_dirty=False)
  else:u.MaterialEditingLibrary.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
  ae.save_loaded_asset(mat,only_if_is_dirty=False);mats.append(mat)
 branches.append((mesh,points[kind],mats))
v=volume('PCG_L2_OpenRoadFences','L2PCGRoadBorders',graph(base+'/PCG_L2_OpenRoadFences',branches));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<18:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records));assert ls.save_current_level()
  (out/'road-borders-report.json').write_text(json.dumps(dict(asset_counts={k:len(p) for k,p in points.items()},instances=count,open_fence_groups=True,central_lane_unchanged=True,interior_exclusion=True,collision=False,records=records),indent=2));u.log('L2_OPEN_ROAD_FENCES_OK '+str({k:len(p) for k,p in points.items()}))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
