"""Read-only map audit plus transient PCG cleanup/regeneration; never saves the map."""
import unreal as u,json,time,math,hashlib,traceback
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
file=r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap';digest=hashlib.sha256(file.read_bytes()).hexdigest()
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
verges=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGRoadVerges')];assert len(verges)==1
verge_report=json.loads((r/'SourceArt/L2/PCGBuildings/road-verges-report.json').read_text())
verge_components=[c for c in verges[0].get_components_by_class(u.InstancedStaticMeshComponent) if c.get_instance_count()>0]
assert sum(c.get_instance_count() for c in verge_components)==verge_report['instances']
assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for c in verge_components)
u.log('L2_ROAD_VERGES_RELOAD_OK '+str(verge_report['instances']))
borders=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGRoadBorders')];assert len(borders)==1
border_report=json.loads((r/'SourceArt/L2/PCGBuildings/road-borders-report.json').read_text())
assert sum(c.get_instance_count() for c in borders[0].get_components_by_class(u.InstancedStaticMeshComponent))==border_report['instances']
u.log('L2_ROAD_BORDERS_RELOAD_OK '+str(border_report['instances']))
background=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGBackgroundTown')];assert len(background)==1
assert sum(c.get_instance_count() for c in background[0].get_components_by_class(u.InstancedStaticMeshComponent))==125
mountains=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2TownExtension') and a.get_actor_label().startswith('L2Town_Mountain')]
assert len(mountains)==32 and all(not a.static_mesh_component.get_editor_property('visible') and a.get_editor_property('hidden') for a in mountains)
u.log('L2_BACKGROUND_RELOAD_OK 125 buildings / 32 hidden mountain actors')
front_background=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGFrontTown')];assert len(front_background)==1
assert sum(c.get_instance_count() for c in front_background[0].get_components_by_class(u.InstancedStaticMeshComponent))==38
u.log('L2_FRONT_BACKGROUND_RELOAD_OK 38')
enclosure=[a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGTownEnclosure')];assert len(enclosure)==1
assert sum(c.get_instance_count() for c in enclosure[0].get_components_by_class(u.InstancedStaticMeshComponent))==35
u.log('L2_TOWN_ENCLOSURE_RELOAD_OK 35')
rear_report=json.loads((r/'SourceArt/L2/PCGBuildings/background-town-report.json').read_text())
rear_components=background[0].get_components_by_class(u.InstancedStaticMeshComponent)
rear_transforms=[c.get_instance_transform(i,world_space=True) for c in rear_components for i in range(c.get_instance_count())]
for expected in rear_report['placements']:
 matches=[t for t in rear_transforms if math.hypot(t.translation.x-expected['x'],t.translation.y-expected['y'])<1]
 assert matches and any(abs((t.rotation.rotator().yaw-expected['yaw']+180)%360-180)<.1 for t in matches),'rear orientation mismatch'
u.log('L2_REAR_ORIENTATION_RELOAD_OK '+str(len(rear_report['orientation_changes'])))
actors=list(sub.get_all_level_actors());volumes=[a for a in actors if a.actor_has_tag('L2PCGBuildings')];assert len(volumes)==1,len(volumes)
v=volumes[0];pc=v.get_component_by_class(u.PCGComponent);g=u.load_asset('/Game/Art/L2/PCGBuildings/PCG_L2_ClusteredBuildings');assert g
nodes=[n.get_settings() for n in g.nodes];points=[n for n in nodes if isinstance(n,u.PCGCreatePointsSettings)];spawners=[n for n in nodes if isinstance(n,u.PCGStaticMeshSpawnerSettings)]
assert 4<=len(points)<=8 and len(spawners)==len(points)
assert sum(len(n.points_to_create) for n in points)==64
assert not any(a.actor_has_tag('L2DenseBuildings') for a in actors),'stale manually placed buildings'
sampling=json.loads((r/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text());sampling['roads']=sampling['road_polygons'];sampling['masks']=sampling['gameplay_masks'];expected=sampling['placements']
source=(r/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(source[source.index('def rect'):source.index('rng=random.Random')])
def inspect():
 comps=[c for c in v.get_components_by_class(u.InstancedStaticMeshComponent) if c.get_instance_count()>0];actual=[]
 for c in comps:
  mesh=c.static_mesh;assert mesh and '/PCGBuildings/' in mesh.get_path_name();assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
  b=mesh.get_bounds();o=b.origin;e=b.box_extent
  for i in range(c.get_instance_count()):
   t=c.get_instance_transform(i,world_space=True);p=t.translation;s=t.scale3d;q=t.rotation.rotator();co=math.cos(math.radians(q.yaw));si=math.sin(math.radians(q.yaw));poly=[]
   for x,y in [(o.x-e.x,o.y-e.y),(o.x+e.x,o.y-e.y),(o.x+e.x,o.y+e.y),(o.x-e.x,o.y+e.y)]:poly.append((p.x+x*s.x*co-y*s.y*si,p.y+x*s.x*si+y*s.y*co))
   assert not any(overlap(poly,mask if isinstance(mask[0],list) else rect(mask)) for mask in sampling['roads']+sampling['masks']),'road/gameplay overlap'
   assert not any(overlap(poly,entry['poly']) for entry in actual),'building overlap'
   assert min(math.hypot(p.x-x['x'],p.y-x['y']) for x in expected)<1,'unexpected placement'
   actual.append(dict(x=round(p.x,2),y=round(p.y,2),yaw=round(q.yaw,2),poly=poly))
 return actual
before=inspect();assert len(before)==64
pc.cleanup_local(True)
state={'at':time.monotonic(),'stage':0}
def tick(dt):
 if time.monotonic()-state['at']<4:return
 try:
  if state['stage']==0:
   count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
   assert count==0,count;pc.generate_local(True);state.update(stage=1,at=time.monotonic());return
  after=inspect()
  if len(after)!=64 and time.monotonic()-state['at']<60:return
  assert len(after)==64,len(after)
  assert sorted((x['x'],x['y'],x['yaw']) for x in before)==sorted((x['x'],x['y'],x['yaw']) for x in after)
  assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
  (r/'Artifacts/L2-PCG-audit.json').write_text(json.dumps(dict(pcg_volumes=1,point_nodes=len(points),spawner_nodes=len(spawners),loaded_instances=64,cleanup_instances=0,regenerated_instances=64,road_and_gameplay_masks=len(sampling['roads'])+len(sampling['masks']),road_and_building_overlaps=0,duplicates=0,regenerated_positions_identical=True,map_unchanged=True,collision='NoCollision'),indent=2))
  u.log('L2_PCG_AUDIT_OK')
 except Exception:
  (r/'Artifacts/L2-PCG-audit-error.txt').write_text(traceback.format_exc());u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);exec((r/'Artifacts/CaptureL2TownEnclosure.py').read_text(encoding='utf-8-sig'),globals())
handle=u.register_slate_post_tick_callback(tick)









