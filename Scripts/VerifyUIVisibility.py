import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_dir()).resolve()/'Artifacts/UI-VisibilityFix'
out.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);ws=u.get_editor_subsystem(u.UnrealEditorSubsystem)
s={'at':time.monotonic(),'i':-1,'checks':[]};steps=[]
def refs():
 w=ws.get_game_world();return w,u.GameplayStatics.get_actor_of_class(w,u.WMDirector),u.GameplayStatics.get_player_controller(w,0)
def add(fn,delay=3):steps.append((fn,delay))
def setup(who):
 w,d,p=refs();d.start_game()
 a=next(a for a in u.GameplayStatics.get_all_actors_of_class(w,u.WMNPCVisual) if who in a.get_component_by_class(u.SkeletalMeshComponent).get_material(0).get_name())
 m=a.get_component_by_class(u.SkeletalMeshComponent);assert m.get_material(0).get_name()=='M_NPC_'+who
 center,ext=a.get_actor_bounds(False);pawn=p.get_controlled_pawn();pawn.get_component_by_class(u.CharacterMovementComponent).disable_movement();pawn.set_actor_location(center+u.Vector(280,0,0),False,True)
 s['target']=center;s['checks'].append({'npc':who,'material':m.get_material(0).get_path_name(),'bounds':str(ext)})
def aim():
 w,d,p=refs();p.set_control_rotation(u.MathLibrary.find_look_at_rotation(p.player_camera_manager.get_camera_location(),s['target']))
def shot(name):u.SystemLibrary.execute_console_command(refs()[0],'Shot showui filename="'+(out/(name+'.png')).as_posix()+'"')
def talk(who):
 w,d,p=refs();n=next(a for a in u.GameplayStatics.get_all_actors_of_class(w,u.WMNode) if str(a.get_editor_property('id'))==who);n.set_actor_location(p.get_controlled_pawn().get_actor_location()+u.Vector(0,0,140),False,True);d.use_node(n)
add(lambda:setup('Innkeeper'));add(aim)
def opened():
 assert refs()[1].get_editor_property('dialogue'), 'Dialogue did not open'
def closed():
 w,d,p=refs();assert not d.get_editor_property('dialogue');assert not p.is_move_input_ignored();assert not p.is_look_input_ignored();assert not u.GameplayStatics.is_game_paused(w)
 s['checks'].append('Dialogue closed and input is not ignored')
for i in range(2):
 add(lambda:talk('Owner'));add(opened);add(lambda i=i:shot('Dialogue'+str(i)));add(lambda:refs()[1].interact());add(closed)
add(lambda:refs()[1].escape());add(lambda:shot('Pause'));add(lambda:refs()[1].escape());add(lambda:refs()[1].call_method('Journal'));add(lambda:shot('Notebook'));add(lambda:refs()[1].escape());add(closed);add(lambda:shot('GameplayRestored'))
def tick(_):
 try:
  if not s.get('init'):
   if ws.get_game_world() or time.monotonic()-s['at']<2:return
   assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');ed.editor_request_begin_play();s['init']=True;s['at']=time.monotonic();return
  if time.monotonic()-s['at']<(12 if s['i']<0 else steps[s['i']][1]):return
  if not refs()[1]:return
  s['i']+=1;s['at']=time.monotonic()
  if s['i']<len(steps):steps[s['i']][0]();return
  finish(True)
 except Exception:finish(False,traceback.format_exc())
def finish(passed,error=''):
 (out/'verification.json').write_text(json.dumps({'passed':passed,'checks':s['checks'],'error':error},indent=2));u.unregister_slate_post_tick_callback(s['handle']);ed.editor_request_end_play();u.SystemLibrary.quit_editor()
if ed.is_in_play_in_editor():ed.editor_request_end_play()
s['handle']=u.register_slate_post_tick_callback(tick);u.EditorPythonScripting.set_keep_python_script_alive(True)
