import unreal as u,json,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/LightingAudit';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
mapfile=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
original=list(sc.get_all_level_actors())
for a in original:
 wrong=a.actor_has_tag('Memory')
 try:wrong=wrong or int(a.get_editor_property('world_filter'))==1
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
views=[('01_reality_street',(2050,8050,350),(1720,8600,220),0),('02_memory_hub',(19800,7450,420),(19250,8000,150),1),('03_archive',(22000,3550,2530),(22000,4700,2440),1),('04_cloud',(32320,7900,2210),(32000,8350,1985),1),('05_horizon',(9300,4400,3300),(8000,8000,1000),0)]
ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage(i):
 _,p,t,w=views[i]
 for a in original:
  wrong=a.actor_has_tag('Reality' if w else 'Memory')
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 for light in original:
  if isinstance(light,u.DirectionalLight):light.get_component_by_class(u.DirectionalLightComponent).set_intensity(100000 if w else 65000)
  if isinstance(light,u.PostProcessVolume):
   settings=light.get_editor_property('settings');settings.set_editor_property('override_color_saturation',True);settings.set_editor_property('color_saturation',u.Vector4(1,1,1,1.1 if w else .65));light.set_editor_property('settings',settings)
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
gpu={key:u.SystemLibrary.get_console_variable_int_value(key) for key in ['r.DynamicGlobalIlluminationMethod','r.ReflectionMethod','r.GenerateMeshDistanceFields','r.Shadow.Virtual.Enable','sg.GlobalIlluminationQuality','sg.ShadowQuality','sg.ReflectionQuality']};(O/'gpu-settings.json').write_text(json.dumps(gpu,indent=2))
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(20 if state['i']==0 else 4):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(O/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==protected
    (O/'preview.json').write_text(json.dumps(dict(formal_map_unchanged=True,temporary_candidates_not_saved=True,views=[v[0] for v in views]),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('REMAINING_PROPS_REVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(shot=False,at=time.monotonic())
 except Exception:
  (O/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
