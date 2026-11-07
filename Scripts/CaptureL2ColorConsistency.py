import unreal as u,time,traceback
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 30']:u.SystemLibrary.execute_console_command(world,cmd)
ed.editor_set_viewport_realtime(True);u.EditorLevelLibrary.editor_set_game_view(True)
for a in sc.get_all_level_actors():a.set_is_temporarily_hidden_in_editor(a.actor_has_tag('Memory') or (isinstance(a,u.WML2CloudPiece) and a.world_filter==1))
views=[('L2ColorConsistency_Street',(-2600,2000,250),(-1800,2500,120)),('L2ColorConsistency_Pharmacy',(600,60,220),(650,-680,150))];state={'i':0,'stage':0,'at':time.monotonic()};task=None

def tick(dt):
 global task
 if time.monotonic()-state['at']<5:return
 try:
  if state['i']>=len(views):u.unregister_slate_post_tick_callback(cb);ed.load_level('/Engine/Maps/Entry');ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');u.log('L2_COLOR_CONSISTENCY_CAPTURE_OK');return
  name,pos,target=views[state['i']]
  if state['stage']==0:
   p=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)));state.update(stage=1,at=time.monotonic())
  elif state['stage']==1:task=u.AutomationLibrary.take_high_res_screenshot(1440,1000,name);state.update(stage=2,at=time.monotonic())
  else:state.update(i=state['i']+1,stage=0,at=time.monotonic())
 except Exception:u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(cb)
cb=u.register_slate_post_tick_callback(tick)
