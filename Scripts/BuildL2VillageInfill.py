"""Dense PCG skyline rings behind the playable town, preserving the foreground layout."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_village_infill.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
base='/Game/Art/L2/PCGBuildings';d=json.loads((out/'streetfront-report.json').read_text());src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')]);ss=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(ss[ss.index('def rect'):ss.index('rng=random.Random')])
meshes=[u.load_asset(base+'/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)];rng=random.Random(20261124);buckets=[[] for _ in meshes];added=[];occupied=[p['footprint'] for p in d['placements']];roads=d['road_polygons'];masks=[m for m in d['gameplay_masks'] if not str(m[-1]).startswith('DistantCloud')]
# Include the long retained outer streets, keeping visible roadway widths intact.
for a in sub.get_all_level_actors():
 if a.get_actor_label() in ['L2Town_Street4','L2Town_Street5','L2Town_Street6']:
  p,e=a.get_actor_bounds(False);roads.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
def add(x,y,mi,yaw,width,height,layer):
 b=meshes[mi].get_bounds();xy=width/(b.box_extent.x*2);sz=height/(b.box_extent.z*2);co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));poly=[(x+xy*(xx*co-yy*si),y+xy*(xx*si+yy*co)) for xx,yy in [(b.origin.x-b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y+b.box_extent.y),(b.origin.x-b.box_extent.x,b.origin.y+b.box_extent.y)]]
 if any(overlap(poly,r,50) for r in roads) or any(overlap(poly,rect(m),100) for m in masks) or any(overlap(poly,p,10) for p in occupied):return False
 z=-40-(b.origin.z-b.box_extent.z)*sz;pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=u.Vector(xy,xy,sz));pt.seed=20261124+len(added)*79;pt.density=1;buckets[mi].append(pt);occupied.append(poly);added.append(dict(x=x,y=y,z=z,yaw=yaw,scale=xy,scale_z=sz,template=mi,height=height,layer=layer,footprint=poly));return True
# Retain both current foreground and rear backdrop footprints.
rear=json.loads((out/'background-town-report.json').read_text())
occupied.extend(p['footprint'] for p in rear['placements'])
occupied.extend(p['footprint'] for p in json.loads((out/'front-background-report.json').read_text())['placements'])
occupied.extend(p['footprint'] for p in json.loads((out/'town-enclosure-report.json').read_text())['placements'])
masks.append((190,1760,-920,1220,'Pharmacy interior'))
for layer,(rx,ry,count) in enumerate([(2700,2600,110),(3400,3200,130),(4800,4600,150),(6200,6000,180),(7600,7400,200),(9000,8700,220)]):
 for i in range(count):
  a=(i+.37*layer)*math.tau/count;angle=math.degrees(a)+90;mi=rng.choice([0,0,2,4,4,6,3,7]);height=rng.uniform(950,1500)+layer*140
  for offset in [0,-120,120,-260,260,-420,420]:
   aa=a+offset/max(rx,ry);rad=rng.uniform(-280,280)
   if add(-650+math.cos(aa)*(rx+rad),math.sin(aa)*(ry+rad),mi,angle+rng.uniform(-5,5),rng.uniform(420,680),height,layer):break
assert len(added)>=20,len(added)
branches=[(m,p,None) for m,p in zip(meshes,buckets)]
plaster=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_GablePlaster')
for i,pts in enumerate(buckets):branches.append((u.load_asset('/Game/Art/L2/Detail/Meshes/SM_GableCap%02d'%i),pts,[plaster]))
v=volume('PCG_L2_VillageInfill','L2PCGVillageInfill',graph(base+'/PCG_L2_VillageInfill',branches));state={'at':time.monotonic()}
def hit(p,cam,angle,elevation):
 # Conservative solid-body silhouette; roof peaks alone do not count as occlusion.
 b=meshes[p['template']].get_bounds();a=math.radians(p['yaw']);co=math.cos(a);si=math.sin(a);dx=cam[0]-p['x'];dy=cam[1]-p['y'];ox=dx*co+dy*si;oy=-dx*si+dy*co;vx=math.cos(angle)*co+math.sin(angle)*si;vy=-math.cos(angle)*si+math.sin(angle)*co;lo=0;hi=1000000
 for origin,direction,mn,mx in [(ox,vx,(b.origin.x-b.box_extent.x)*p['scale'],(b.origin.x+b.box_extent.x)*p['scale']),(oy,vy,(b.origin.y-b.box_extent.y)*p['scale'],(b.origin.y+b.box_extent.y)*p['scale'])]:
  if abs(direction)<1e-6:
   if origin<mn or origin>mx:return False
  else:
   t1=(mn-origin)/direction;t2=(mx-origin)/direction;lo=max(lo,min(t1,t2));hi=min(hi,max(t1,t2))
 if hi<lo:return False
 return cam[2]+lo*math.tan(elevation)<p['height']*.72-40

def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<18:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(added)*2 and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert count==len(added)*2,(count,len(added))
  assert ls.save_current_level()
  cams=[(-650,0,180),(-1750,-1400,180),(-1750,1400,180),(350,-1400,180)]
  gaps={str(cam):[deg for deg in range(-84,85,2) if not any(hit(p,cam,math.radians(deg),math.radians(6)) for p in added)] for cam in cams}
  (out/'village-infill-report.json').write_text(json.dumps(dict(buildings=len(added),instances=count,layers=6,foreground_unchanged=True,road_clear=True,collision=False,visibility_test_elevation_degrees=6,angular_gaps=gaps,placements=added),indent=2));u.log('L2_VILLAGE_INFILL_OK '+str(count)+' angular_gaps='+str({k:len(v) for k,v in gaps.items()}))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);exec((R/'Artifacts/CaptureL2Village.py').read_text(encoding='utf-8-sig'),globals())
handle=u.register_slate_post_tick_callback(tick)





