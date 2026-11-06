import unreal as u,time,traceback
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');actors=list(sub.get_all_level_actors());world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for a in actors:
 if a.actor_has_tag('Memory') or (isinstance(a,u.WML2CloudPiece) and a.get_editor_property('world_filter')==1):
  a.set_is_temporarily_hidden_in_editor(True)
  for c in a.get_components_by_class(u.LightComponent):c.set_visibility(False)

for a in actors:
 if a.get_actor_label() in ['L2Art_Interior_ClueDesk','L2Art_Interior_DeliveryRecord','L2Art_Interior_Books','L2Art_Interior_Chair']:a.set_is_temporarily_hidden_in_editor(False)
u.SystemLibrary.execute_console_command(world,'r.SkyAtmosphere.Visualize 0');u.SystemLibrary.execute_console_command(world,'ShowFlag.VisualizeSkyAtmosphere 0');u.SystemLibrary.execute_console_command(world,'viewmode lit');u.EditorLevelLibrary.editor_set_game_view(True)
views=[('L2Warm_Courtyard',(-900,-1600,350),(850,100,600)),('L2Warm_Cabinet',(600,500,185),(1300,-480,220)),('L2Warm_Attic',(750,400,710),(430,800,670)),('L2Warm_Paper',(600,650,730),(430,800,640))];views=views[3:4];state={'i':0,'stage':0,'at':time.monotonic()};task=None

def tick(dt):
 global task
 if time.monotonic()-state['at']<8:return
 try:
  i=state['i']
  if i>=len(views):u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor();return
  name,pos,target=views[i]
  if state['stage']==0:
   p=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)));state.update(stage=1,at=time.monotonic())
  elif state['stage']==1:u.AutomationLibrary.take_high_res_screenshot(1440,900,name);state.update(stage=2,at=time.monotonic())
  else:state.update(i=i+1,stage=0,at=time.monotonic())
 except Exception:u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)
