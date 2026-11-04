"""Reload pilot, verify real collision queries, and capture the local scope."""
import unreal as u,json,math,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();sub=u.get_editor_subsystem(u.EditorActorSubsystem);ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
d=json.loads((r/'SourceArt/L2/VegetationPilot/report.json').read_text());actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [round(v,4) for v in (p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z)]+[a.get_actor_enable_collision()]
assert {a.get_name():sig(a) for a in actors if a.get_name() in d['protected']}==d['protected']
v=next(a for a in actors if a.actor_has_tag('L2PCGVegetationPilot'));cs=v.get_components_by_class(u.InstancedStaticMeshComponent)
assert sum(c.get_instance_count() for c in cs)==d['instances']
assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for c in cs)
terrain=[a for a in actors if a.actor_has_tag('L2PilotTerrain')];assert len(terrain)==2
assert all(a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION for a in terrain)

import time,traceback
u.EditorLevelLibrary.editor_play_simulate();started=time.monotonic()
def check(dt):
 if time.monotonic()-started<8:return
 u.unregister_slate_post_tick_callback(cb)
 try:
  world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();assert world
  actors=u.GameplayStatics.get_all_actors_of_class(world,u.Actor);terrain=[a for a in actors if a.actor_has_tag('L2PilotTerrain')];ignored=[a for a in actors if a not in terrain]
  def trace(start,end,ignore):
   result=u.SystemLibrary.line_trace_single(world,u.Vector(*start),u.Vector(*end),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,ignore,u.DrawDebugTrace.NONE,True)
   if isinstance(result,tuple):return next((x for x in result if isinstance(x,bool)),bool(result))
   return result is not None
  samples=d['terrain_samples'];tested=[];misses=[]
  for a in terrain:u.log('PILOT_BOUNDS '+a.get_actor_label()+' '+str(a.get_actor_bounds(False))+' '+str(a.static_mesh_component.static_mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')))
  for x,y,z,k in samples[::max(1,len(samples)//140)]:
   if not trace((x,y,z+12),(x,y,z-12),ignored):misses.append([x,y,z])
   tested.append([x,y,z,k])
  assert not misses,('missing collision samples',misses[:8])
  # Central interaction surface must not gain any pilot terrain.
  for x in range(-1800,1600,300):
   for y in range(-1500,1600,300):assert not trace((x,y,100),(x,y,-100),ignored),('center terrain intrusion',x,y)
  assert not trace((110,500,100),(265,500,100),[]),'pharmacy doorway blocked'
  assert not trace((110,500,230),(265,500,230),[]),'pharmacy doorway head blocked'
  # Neighboring surface centers quantify smoothness of the walkable relief.
  heights={(round(x),round(y)):z for x,y,z,k in samples};max_grade=0
  for (x,y),z in heights.items():
   for dx,dy in [(80,0),(0,80)]:
    if (x+dx,y+dy) in heights:max_grade=max(max_grade,abs(heights[(x+dx,y+dy)]-z)/80)
  assert max_grade<math.tan(math.radians(25)),max_grade
  report=dict(reloaded_instances=d['instances'],trees=d['trees'],collision_ray_tests=len(tested),collision_misses=misses,max_sampled_slope_degrees=math.degrees(math.atan(max_grade)),center_unchanged=True,doorway_clear=True,protected_gameplay_unchanged=True,vegetation_collision=False,max_rise_cm=d['max_rise_cm'])
  (r/'SourceArt/L2/VegetationPilot/reload-check.json').write_text(json.dumps(report,indent=2));u.log('L2_PILOT_RELOAD_OK '+str(report))
  
 except Exception:u.log_error(traceback.format_exc())
 u.EditorLevelLibrary.editor_end_play();u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(check)
