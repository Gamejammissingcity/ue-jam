"""Rear PCG arc blocks: inward fronts, grouped side-facing roofs, synchronized gables."""
import unreal as u,json,math,random,time,traceback,copy
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_rear_arc_blocks.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
names=['background-town-report.json','town-enclosure-report.json'];baseline=out/'rear-arc-baseline.json'
if not baseline.exists():baseline.write_text(json.dumps({name:json.loads((out/name).read_text()) for name in names},indent=2))
original=json.loads(baseline.read_text());reports=copy.deepcopy(original);main=json.loads((out/'streetfront-report.json').read_text());external=[p['footprint'] for p in main['placements']]+[p['footprint'] for p in json.loads((out/'front-background-report.json').read_text())['placements']];roads=list(main['road_polygons']);masks=list(main['gameplay_masks'])+[(190,1760,-920,1220,'Pharmacy')]
s=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(s[s.index('def rect'):s.index('rng=random.Random')]);meshes=[u.load_asset('/Game/Art/L2/PCGBuildings/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)];rng=random.Random(20261119)
for a in sub.get_all_level_actors():
 if a.get_actor_label() in ['L2Town_Street4','L2Town_Street5','L2Town_Street6']:
  p,e=a.get_actor_bounds(False);roads.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
allpoints=[p for name in names for p in reports[name]['placements']];selected=[];changes=[]
for index,p in enumerate(allpoints):
 if p['x']>=-650:continue
 selected.append(index);old=copy.deepcopy(p);b=meshes[p['template']].get_bounds();o=b.origin;e=b.box_extent;aa=math.radians(old['yaw']);cx=old['x']+old['scale']*(o.x*math.cos(aa)-o.y*math.sin(aa));cy=old['y']+old['scale']*(o.x*math.sin(aa)+o.y*math.cos(aa));polar=math.atan2(cy,cx+650);rad=math.hypot(cx+650,cy);inward=math.degrees(polar)-90;base=round(inward/15)*15;offset=[0,-18,22,90,-90,0][(index//3)%6];targets=[base+offset+rng.uniform(-4,4),inward+rng.uniform(-5,5),inward+90,inward-90,old['yaw']+180];success=False
 for factor in [1,.97,.93]:
  if success:break
  for tangent_shift in [0,-100,100,-200,200]:
   if success:break
   angle=polar+tangent_shift/max(rad,1);ncx=-650+math.cos(angle)*rad;ncy=math.sin(angle)*rad
   for yaw in targets:
    co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));scale=old['scale']*factor;x=ncx-scale*(o.x*co-o.y*si);y=ncy-scale*(o.x*si+o.y*co);poly=[(x+scale*(xx*co-yy*si),y+scale*(xx*si+yy*co)) for xx,yy in [(o.x-e.x,o.y-e.y),(o.x+e.x,o.y-e.y),(o.x+e.x,o.y+e.y),(o.x-e.x,o.y+e.y)]]
    if any(overlap(poly,r,50) for r in roads) or any(overlap(poly,rect(m),100) for m in masks):continue
    if any(overlap(poly,q,8) for q in external+[q['footprint'] for j,q in enumerate(allpoints) if j!=index]):continue
    p.update(x=x,y=y,yaw=yaw,scale=scale,footprint=poly);changes.append(dict(index=index,yaw_before=old['yaw'],yaw_after=yaw,tangent_shift_cm=tangent_shift,scale_factor=factor));success=True;break
assert len(changes)>=45,(len(changes),len(selected))
pairs=[(original[name]['placements'][i],reports[name]['placements'][i]) for name in names for i in range(len(reports[name]['placements']))]
volumes=[];expected={};actors=list(sub.get_all_level_actors())
for tag,path,count in [('L2PCGBackgroundTown','/Game/Art/L2/PCGBuildings/PCG_L2_BackgroundTown',125),('L2PCGTownEnclosure','/Game/Art/L2/PCGBuildings/PCG_L2_TownEnclosure',35),('L2PCGGableClosures','/Game/Art/L2/Detail/PCG_L2_GableClosures',269)]:
 g=ae.load_asset(path)
 for node in g.nodes:
  settings=node.get_settings()
  if not isinstance(settings,u.PCGCreatePointsSettings):continue
  points=list(settings.points_to_create)
  for point in points:
   t=point.transform;pos=t.translation;match=next(((old,new) for old,new in pairs if min(math.hypot(pos.x-old['x'],pos.y-old['y']),math.hypot(pos.x-new['x'],pos.y-new['y']))<1),None)
   if match:
    old,p=match;point.transform=u.Transform(location=u.Vector(p['x'],p['y'],p['z']),rotation=u.Rotator(pitch=0,yaw=p['yaw'],roll=0),scale=u.Vector(p['scale'],p['scale'],p['scale_z']))
  settings.set_editor_property('points_to_create',points)
 assert ae.save_loaded_asset(g,only_if_is_dirty=False)
 v=next(a for a in actors if a.actor_has_tag(tag));pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);volumes.append((v,pc));expected[v.get_name()]=count
state={'at':time.monotonic(),'stage':0}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<5:return
 if state['stage']==0:
  for v,pc in volumes:pc.generate_local(True)
  state.update(stage=1,at=time.monotonic());return
 actual={v.get_name():sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent)) for v,pc in volumes}
 if actual!=expected and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert actual==expected,(actual,expected);assert ls.save_current_level()
  for name in names:
   reports[name]['arc_orientation_updated']=True;(out/name).write_text(json.dumps(reports[name],indent=2))
  (out/'rear-arc-report.json').write_text(json.dumps(dict(selected=len(selected),changed=len(changes),center=[-650,0],facing='Inward fronts, grouped oblique and side-facing roofs',road_clear=True,gables_synchronized=True,material_overrides_retained=True,changes=changes),indent=2));u.log('L2_REAR_ARC_BLOCKS_OK changed='+str(len(changes))+' selected='+str(len(selected)))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
