"""Reload checks, collision sampling, screenshots, and actual character stair traversal."""
import unreal as u,json,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());d=json.loads((R/'Artifacts/l2-interior-repair.json').read_text(encoding='utf-8'))
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]]
assert {a.get_name():sig(a) for a in actors if a.get_name() in d['protected']}==d['protected']
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def trace(start,end,ignore=[]):
 result=u.SystemLibrary.line_trace_single(world,u.Vector(*start),u.Vector(*end),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,ignore,u.DrawDebugTrace.NONE,True)
 if isinstance(result,tuple):return next((x for x in result if isinstance(x,bool)),bool(result))
 return result is not None
for i in range(27):
 y=-770+(i+.5)*32;z=(i+1)*20
 assert trace((1430,y,z+1),(1430,y,z-2)),('tread',i)
 assert not trace((1430,y,z+5),(1430,y,z+185)),('headroom',i)
assert not trace((110,500,100),(500,500,100));assert not trace((110,500,230),(500,500,230))
report=dict(reloaded=True,protected_gameplay_unchanged=True,stair_tread_tests=27,stair_headroom_tests=27,doorway_clear=True)
views=[('L2Interior_After',False,(600,500,185),(1300,-480,220)),('L2Interior_Counter',False,(1200,100,185),(600,-650,200)),('L2Interior_Attic',True,(750,400,710),(430,800,670))]
u.SystemLibrary.execute_console_command(world,'r.SkyAtmosphere.Visualize 0');u.SystemLibrary.execute_console_command(world,'ShowFlag.VisualizeSkyAtmosphere 0');u.SystemLibrary.execute_console_command(world,'viewmode lit');u.EditorLevelLibrary.editor_set_game_view(True)
state={'stage':'view','at':time.monotonic(),'index':0};task=None

def tick(dt):
 global task
 try:
  age=time.monotonic()-state['at'];stage=state['stage']
  if stage=='view':
   if state['index']>=len(views):
    ls.editor_request_begin_play();state.update(stage='pie',at=time.monotonic());return
   name,memory,pos,target=views[state['index']]
   for a in actors:
    hidden=(a.actor_has_tag('Reality') if memory else a.actor_has_tag('Memory')) or (isinstance(a,u.WML2CloudPiece) and a.get_editor_property('world_filter')==1)
    a.set_is_temporarily_hidden_in_editor(hidden)
   p=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)));state.update(stage='shot',at=time.monotonic())
  elif stage=='shot' and age>6:
   task=u.AutomationLibrary.take_high_res_screenshot(1440,900,views[state['index']][0]);state.update(stage='shotwait',at=time.monotonic())
  elif stage=='shotwait' and age>2 and (not task or task.is_task_done()):state.update(stage='view',index=state['index']+1,at=time.monotonic())
  elif stage=='pie' and age>8:
   gw=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world();assert gw,'no PIE world'
   p=u.GameplayStatics.get_player_character(gw,0);assert p,'no character'
   directors=u.GameplayStatics.get_all_actors_of_class(gw,u.WMDirector);q=directors[0];q.set_editor_property('bMainMenu',False);q.set_editor_property('bPaused',False)
   p.set_actor_location(u.Vector(1430,-830,92),False,True);state.update(stage='up',at=time.monotonic(),pawn=p)
  elif stage in ['up','down']:
   p=state['pawn'];v=p.get_actor_location();p.add_movement_input(u.Vector(0,1 if stage=='up' else -1,0),1,True)
   if stage=='up' and v.y>320 and v.z>620:
    report['physical_stair_ascent']=True;state.update(stage='down',at=time.monotonic())
   elif stage=='down' and v.y<-810 and v.z<110:
    report['physical_stair_descent']=True;finish()
   elif age>18:raise AssertionError('stair traversal stalled '+stage+' '+str(v))
 except Exception:
  report['error']=traceback.format_exc();u.log_error(report['error']);finish()
def finish():
 (R/'Artifacts/l2-interior-verify.json').write_text(json.dumps(report,indent=2));u.unregister_slate_post_tick_callback(cb);u.EditorLevelLibrary.editor_end_play();u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)

