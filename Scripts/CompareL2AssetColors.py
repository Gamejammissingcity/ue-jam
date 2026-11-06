import unreal as u,time,json,traceback,math
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sc.get_all_level_actors());world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 30']:u.SystemLibrary.execute_console_command(world,cmd)
ed.editor_set_viewport_realtime(True);u.EditorLevelLibrary.editor_set_game_view(True)
p=next(a for a in aa if isinstance(a,u.WML2CloudPiece) and str(a.id)=='ClearDashSeal');paper=next(c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionLabelFinal') and 'Paper' in c.get_name());loc=paper.get_world_location();rot=paper.get_world_rotation();f=rot.get_forward_vector();camera=loc+f*220+u.Vector(0,0,45)
views=[('L2Compare_WellStone',(-1850,100,320),(-1000,850,140),False),('L2Compare_StairWood',(700,500,240),(1430,-300,350),False),('L2Compare_PotionSeal',tuple(camera.to_tuple()),tuple(loc.to_tuple()),True)];state={'i':0,'stage':0,'at':time.monotonic()};task=None

def tick(dt):
 global task
 if time.monotonic()-state['at']<8:return
 try:
  if state['i']>=len(views):u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor();return
  name,pos,target,memory=views[state['i']]
  if state['stage']==0:
   for a in aa:
    hide=a.actor_has_tag('Reality' if memory else 'Memory') or (isinstance(a,u.WML2CloudPiece) and a.world_filter==(0 if memory else 1));a.set_is_temporarily_hidden_in_editor(hide)
    for c in a.get_components_by_class(u.LightComponent):
     if a.actor_has_tag('Reality') or a.actor_has_tag('Memory'):c.set_visibility(not hide)
    if a.actor_has_tag('L2RealitySun'):
     c=a.get_component_by_class(u.DirectionalLightComponent);c.set_editor_property('use_temperature',not memory);c.set_intensity(52000 if memory else 45000);c.set_light_color(u.LinearColor(.86,.91,1,1) if memory else u.LinearColor(1,1,1,1))
    if a.actor_has_tag('L2RealityFill'):a.get_component_by_class(u.DirectionalLightComponent).set_intensity(26000 if memory else 11000)
   if memory:p.set_is_temporarily_hidden_in_editor(False)
   pp=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(pp,u.MathLibrary.find_look_at_rotation(pp,u.Vector(*target)));state.update(stage=1,at=time.monotonic())
  elif state['stage']==1:task=u.AutomationLibrary.take_high_res_screenshot(1440,1000,name);state.update(stage=2,at=time.monotonic())
  else:state.update(i=state['i']+1,stage=0,at=time.monotonic())
 except Exception:u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)
