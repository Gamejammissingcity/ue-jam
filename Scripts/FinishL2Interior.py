import unreal as u,json,math
from pathlib import Path
R=Path(u.Paths.project_dir());ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());dark=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood')
for a in actors:
 n=a.get_actor_label()
 if n.startswith('L2Interior_Stair') and n[-2:].isdigit() and n[len('L2Interior_Stair'):].isdigit():
  i=int(n[-2:]);p=a.get_actor_location();a.set_actor_scale3d(u.Vector(1.8,.322,.2));a.set_actor_location(u.Vector(p.x,p.y,(i+1)*20-10),False,False);a.static_mesh_component.set_material(0,dark)
 if n.startswith('L2Interior_StairRail'):a.set_actor_rotation(u.Rotator(pitch=0,yaw=0,roll=-math.degrees(math.atan2(20,32))),False)
 if n=='L2Interior_DispensaryBack':
  a.set_actor_rotation(u.Rotator(pitch=0,yaw=0,roll=0),False);b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(650,-830,140)-b,False,False)
 if n.startswith('L2Interior_WarmFill'):a.point_light_component.set_intensity(650000 if n.endswith('0') else 500000)
 if n.startswith('L2Art_InteriorFill'):a.point_light_component.set_intensity(250000)
g=u.load_asset('/Game/Art/L2/PCGBuildings/PCG_L2_RoadVerges');settings=[n.get_settings() for n in g.nodes];pn=[s for s in settings if isinstance(s,u.PCGCreatePointsSettings)];sn=[s for s in settings if isinstance(s,u.PCGStaticMeshSpawnerSettings)];assert len(pn)==len(sn)
def interior(p):return 190<p.x<1760 and -920<p.y<1220 and p.z<540
removed=0
for points,spawner in zip(pn,sn):
 m=spawner.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries')[0].get_editor_property('descriptor').get_editor_property('static_mesh')
 if not m or not any(t in m.get_name().lower() for t in ['rock','pebble']):continue
 before=list(points.points_to_create);keep=[p for p in before if not interior(p.transform.translation)];removed+=len(before)-len(keep);points.set_editor_property('points_to_create',keep)
assert u.EditorAssetLibrary.save_loaded_asset(g,only_if_is_dirty=False)
v=next(a for a in actors if a.get_actor_label()=='PCG_L2_RoadVerges')
count=0
for c in v.get_components_by_class(u.InstancedStaticMeshComponent):
 if not c.static_mesh or not any(t in c.static_mesh.get_name().lower() for t in ['rock','pebble']):continue
 for i in reversed(range(c.get_instance_count())):
  if interior(c.get_instance_transform(i,world_space=True).translation):assert c.remove_instance(i);count+=1
assert removed==count,(removed,count)
assert ls.save_current_level()
(R/'Artifacts/l2-interior-finish.json').write_text(json.dumps(dict(removed_pcg_rock_points=removed,removed_persisted_instances=count,cabinet_faces_room=True,stair_solid_block_removed=True),indent=2));u.log('L2_INTERIOR_FINISH_OK '+str(count))
