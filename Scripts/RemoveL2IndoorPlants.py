"""Remove plants penetrating room footprints from persisted PCG graphs and old static dressing."""
import unreal as u,json,math,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_indoor_plant_cleanup.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
src=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(src[src.index('def rect'):src.index('rng=random.Random')]);exec((R/'Scripts/L2InteriorMasks.py').read_text(encoding='utf-8-sig'))
interiors=house_interiors(json.loads((out/'streetfront-report.json').read_text()),json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text(encoding='utf-8-sig')))
# Retained non-PCG background houses have their own visible mass actors.
for a in sub.get_all_level_actors():
 if a.get_actor_label().startswith('L2Town_House') and a.get_actor_label().endswith('_Base'):
  p,e=a.get_actor_bounds(False);interiors.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
def isplant(mesh):return mesh and any(n in mesh.get_name() for n in ['Grass','Clover','Flower','Fern','Bush','Plant'])
def intersects(mesh,t):
 b=mesh.get_bounds();p=t.translation;s=t.scale3d;a=math.radians(t.rotation.rotator().yaw);co=math.cos(a);si=math.sin(a)
 poly=[(p.x+x*s.x*co-y*s.y*si,p.y+x*s.x*si+y*s.y*co) for x,y in [(b.origin.x-b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y+b.box_extent.y),(b.origin.x-b.box_extent.x,b.origin.y+b.box_extent.y)]]
 return any(overlap(poly,room) for room in interiors)
removed={};volumes=[];expected={}
for label,path,tag in [('RoadVerges','PCG_L2_RoadVerges','L2PCGRoadVerges'),('FacadeEdges','PCG_L2_FacadeEdges','L2PCGStreetEdges')]:
 g=ae.load_asset('/Game/Art/L2/PCGBuildings/'+path);nodes=[n.get_settings() for n in g.nodes];pn=[s for s in nodes if isinstance(s,u.PCGCreatePointsSettings)];sn=[s for s in nodes if isinstance(s,u.PCGStaticMeshSpawnerSettings)];assert len(pn)==len(sn)
 total=0;deleted=0
 for points,spawner in zip(pn,sn):
  entries=spawner.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries');assert len(entries)==1;mesh=entries[0].get_editor_property('descriptor').get_editor_property('static_mesh');before=list(points.points_to_create)
  keep=[p for p in before if not (isplant(mesh) and intersects(mesh,p.transform))];deleted+=len(before)-len(keep);total+=len(keep);points.set_editor_property('points_to_create',keep)
 assert ae.save_loaded_asset(g,only_if_is_dirty=False)
 v=next(a for a in sub.get_all_level_actors() if a.actor_has_tag(tag));pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);volumes.append((v,pc));expected[v.get_name()]=total;removed[label]=deleted
static_removed=[]
for a in list(sub.get_all_level_actors()):
 if not isinstance(a,u.StaticMeshActor):continue
 mesh=a.static_mesh_component.static_mesh
 if isplant(mesh) and intersects(mesh,a.get_actor_transform()):static_removed.append(a.get_actor_label());sub.destroy_actor(a)
state={'at':time.monotonic(),'stage':0}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<5:return
 if state['stage']==0:
  for v,pc in volumes:pc.generate_local(True)
  state.update(stage=1,at=time.monotonic());return
 actual={v.get_name():sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent)) for v,pc in volumes}
 if actual!=expected and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert actual==expected,(actual,expected)
  remaining=0
  for v,pc in volumes:
   for c in v.get_components_by_class(u.InstancedStaticMeshComponent):
    if isplant(c.static_mesh):
     for i in range(c.get_instance_count()):remaining+=int(intersects(c.static_mesh,c.get_instance_transform(i,world_space=True)))
  assert remaining==0,remaining
  assert ls.save_current_level()
  (out/'indoor-plant-cleanup.json').write_text(json.dumps(dict(removed_pcg_plants=removed,removed_static_plants=static_removed,remaining_indoor_plants=remaining,room_masks=len(interiors),pcg_instances_after=actual),indent=2));u.log('L2_INDOOR_PLANTS_CLEAN_OK '+str(removed)+' static='+str(len(static_removed)))
 except Exception:u.log_error(traceback.format_exc());(out/'indoor-plant-error.txt').write_text(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)

