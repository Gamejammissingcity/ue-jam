import unreal as u,json,math
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
d=json.loads((r/'SourceArt/L2/PharmacyDetail/report.json').read_text());actors=list(sub.get_all_level_actors());v=next(a for a in actors if a.actor_has_tag('L2PCGPharmacyEnvelope'));cs=v.get_components_by_class(u.InstancedStaticMeshComponent)
assert sum(c.get_instance_count() for c in cs)==d['instances']
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(t,4) for t in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]]
assert {a.get_name():sig(a) for a in actors if a.get_name() in d['protected']}==d['protected']
actual=[]
for c in cs:
 for i in range(c.get_instance_count()):
  t=c.get_instance_transform(i,world_space=True);p=t.translation;actual.append((p,c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION))
for part in d['parts']:
 if part['kind'] not in ['Envelope','WindowPane','GroundFloorSeal','AtticEastEdge','AtticNorthEdge']:continue
 assert any((p-u.Vector(*part['pos'])).length()<.1 and collision for p,collision in actual),part
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def trace(start,end):
 result=u.SystemLibrary.line_trace_single(world,u.Vector(*start),u.Vector(*end),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
 if isinstance(result,tuple):return next((x for x in result if isinstance(x,bool)),bool(result))
 return result is not None
miss=[];rays=0
for w in d['walls']:
 for s in range(int(w['lo'])+30,int(w['hi'])-10,40):
  for z in range(30,855,40):
   if any(h[4]=='door' and h[0]-2<=s<=h[1]+2 and h[2]<=z<=h[3]+2 for h in w['holes']):continue
   f=w['fixed'];a=(f-65,s,z) if w['axis']=='x' else (s,f-65,z);b=(f+65,s,z) if w['axis']=='x' else (s,f+65,z)
   if not trace(a,b):miss.append((w['name'],s,z))
   rays+=1
assert not miss,miss[:20]
gable_rays=0
for y in [-920,1220]:
 for z in range(900,1360,40):
  half=785 if z<=934 else 785*(1378-z)/(1378-934)
  for x in range(int(975-half)+15,int(975+half)-10,40):
   assert trace((x,y-65,z),(x,y+65,z)),('gable',x,y,z)
   assert trace((x,y+65,z),(x,y-65,z)),('gable_reverse',x,y,z)
   gable_rays+=2
u.log('L2_PHARMACY_GABLE_RAYS_OK '+str(gable_rays))
# Door center remains physically open at body and head height.
assert not trace((110,500,100),(265,500,100));assert not trace((110,500,230),(265,500,230))
assert sum(c.get_instance_count() for a in actors if a.actor_has_tag('L2PCGBuildings') for c in a.get_components_by_class(u.InstancedStaticMeshComponent))==64
assert sum(c.get_instance_count() for a in actors if a.actor_has_tag('L2PCGGableClosures') for c in a.get_components_by_class(u.InstancedStaticMeshComponent))==269
(r/'SourceArt/L2/PharmacyDetail/reload-check.json').write_text(json.dumps(dict(instances=d['instances'],wall_ray_tests=rays,gable_ray_tests=gable_rays,wall_ray_misses=miss,door_clear=True,protected_gameplay_unchanged=True),indent=2));u.log('L2_PHARMACY_RELOAD_OK rays='+str(rays))
u.SystemLibrary.execute_console_command(world,'MAP CHECK')
u.SystemLibrary.execute_console_command(world,'r.SkyAtmosphere.Visualize 0');u.SystemLibrary.execute_console_command(world,'ShowFlag.VisualizeSkyAtmosphere 0');u.SystemLibrary.execute_console_command(world,'viewmode lit');u.EditorLevelLibrary.editor_set_game_view(True)
for a in actors:
 if a.actor_has_tag('Memory') or (isinstance(a,u.WML2CloudPiece) and a.get_editor_property('world_filter')==1):a.set_is_temporarily_hidden_in_editor(True)
views=[('L2Pharmacy_Envelope',(-1200,450,240),(700,450,540)),('L2Pharmacy_Corner',(-800,-1600,400),(850,150,650)),('L2Pharmacy_Interior',(600,500,185),(1650,-200,250)),('L2Pharmacy_Attic',(600,600,690),(1600,1000,740))]
index=0;frames=0;stage=0;task=None
def tick(dt):
 global index,frames,stage,task
 frames+=1
 if frames<120:return
 if stage==0:
  if index>=len(views):u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor();return
  name,pos,target=views[index];p=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)));stage=1;frames=0
 elif stage==1:task=u.AutomationLibrary.take_high_res_screenshot(1440,900,views[index][0]);stage=2;frames=0
 elif stage==2:
  if task and not task.is_task_done():return
  index+=1;stage=0;frames=0
cb=u.register_slate_post_tick_callback(tick)


