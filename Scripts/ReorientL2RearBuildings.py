"""Reorient the rear PCG skyline around fixed footprint centers."""
import unreal as u,json,math,random,time,traceback,copy
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_rear_orientation.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
base='/Game/Art/L2/PCGBuildings';file=out/'background-town-report.json';d=json.loads(file.read_text());baseline=out/'rear-orientation-baseline.json'
if not baseline.exists():baseline.write_text(json.dumps(d,indent=2))
d=json.loads(baseline.read_text());placements=copy.deepcopy(d['placements']);main=json.loads((out/'streetfront-report.json').read_text());source=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(source[source.index('def rect'):source.index('rng=random.Random')]);src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')])
meshes=[u.load_asset(base+'/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)];external=[p['footprint'] for p in main['placements']]
for name in ['front-background-report.json','town-enclosure-report.json']:external.extend(p['footprint'] for p in json.loads((out/name).read_text())['placements'])
roads=list(main['road_polygons']);masks=main['gameplay_masks']
for a in sub.get_all_level_actors():
 if a.get_actor_label() in ['L2Town_Street4','L2Town_Street5','L2Town_Street6']:
  p,e=a.get_actor_bounds(False);roads.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
rng=random.Random(20261116);changed=[];selected=[]
for index,p in enumerate(placements):
 if p['x']>=-650:continue
 selected.append(index);b=meshes[p['template']].get_bounds();o=b.origin;e=b.box_extent;old=copy.deepcopy(p);a=math.radians(p['yaw']);cx=p['x']+p['scale']*(o.x*math.cos(a)-o.y*math.sin(a));cy=p['y']+p['scale']*(o.x*math.sin(a)+o.y*math.cos(a))
 group=int((math.atan2(cy,cx+650)+math.pi)*6/math.pi);bias=[-22,18,-15,27][group%4];deltas=([90,-90] if index%4==0 else [])+[bias+rng.uniform(-5,5),-bias,rng.choice([-12,12]),rng.choice([-7,7])]
 success=False
 for factor in [1,.97,.94]:
  if success:break
  for delta in deltas:
   yaw=old['yaw']+delta;co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));s=old['scale']*factor;x=cx-s*(o.x*co-o.y*si);y=cy-s*(o.x*si+o.y*co);poly=[(x+s*(xx*co-yy*si),y+s*(xx*si+yy*co)) for xx,yy in [(o.x-e.x,o.y-e.y),(o.x+e.x,o.y-e.y),(o.x+e.x,o.y+e.y),(o.x-e.x,o.y+e.y)]]
   if any(overlap(poly,r,50) for r in roads) or any(overlap(poly,rect(m),100) for m in masks):continue
   if any(overlap(poly,q,8) for q in external+[q['footprint'] for j,q in enumerate(placements) if j!=index]):continue
   p.update(x=x,y=y,yaw=yaw,scale=s,footprint=poly);changed.append(dict(index=index,delta_degrees=delta,xy_scale_factor=factor));success=True;break
assert len(changed)>=20,(len(changed),len(selected))
buckets=[[] for _ in meshes]
for p in placements:
 point=u.PCGPoint();point.transform=u.Transform(location=u.Vector(p['x'],p['y'],p['z']),rotation=u.Rotator(pitch=0,yaw=p['yaw'],roll=0),scale=u.Vector(p['scale'],p['scale'],p['scale_z']));point.density=1;point.seed=20261116+sum(len(x) for x in buckets);buckets[p['template']].append(point)
v=volume('PCG_L2_BackgroundTown','L2PCGBackgroundTown',graph(base+'/PCG_L2_BackgroundTown',[(m,p,None) for m,p in zip(meshes,buckets)]));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<18:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=125 and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert count==125,count;assert ls.save_current_level();d.update(placements=placements,orientation_changes=changed,rear_buildings_examined=len(selected),road_clear=True);d.pop('angular_gaps',None);file.write_text(json.dumps(d,indent=2));u.log('L2_REAR_ORIENTATION_OK changed='+str(len(changed))+' selected='+str(len(selected)))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
