import unreal as u,json,time,traceback
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sub.get_all_level_actors());world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();hidden=u.load_asset('/Game/Art/L2/Detail/Pharmacy/M_Pharmacy_CollisionOnly')
new=[a for a in aa if a.actor_has_tag('L2UserPackArt')];assert len(new)==5
for a in aa:
 if a.get_actor_label()=='L2Art_LeverHandle':
  for child in a.get_attached_actors():
   for c in child.get_components_by_class(u.StaticMeshComponent):
    for i in range(c.get_num_materials()):c.set_material(i,hidden)
ls.save_current_level()
for a in aa:
 if a.actor_has_tag('Memory') or (isinstance(a,u.WML2CloudPiece) and a.get_editor_property('world_filter')==1):
  a.set_is_temporarily_hidden_in_editor(True)
  for c in a.get_components_by_class(u.LightComponent):c.set_visibility(False)
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit']:u.SystemLibrary.execute_console_command(world,cmd)
u.EditorLevelLibrary.editor_set_game_view(True)
views=[('L2Pack_WellReview',(-2000,100,420),(-1100,800,150)),('L2Pack_StairReview',(700,500,260),(1430,-280,320))];views=views[1:2];state={'i':0,'s':0,'at':time.monotonic()}
def tick(dt):
 if time.monotonic()-state['at']<10:return
 try:
  if state['i']>=len(views):u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor();return
  name,pos,target=views[state['i']]
  if state['s']==0:
   p=u.Vector(*pos);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)));state.update(s=1,at=time.monotonic())
  elif state['s']==1:u.AutomationLibrary.take_high_res_screenshot(1440,900,name);state.update(s=2,at=time.monotonic())
  else:state.update(i=state['i']+1,s=0,at=time.monotonic())
 except Exception:u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)
