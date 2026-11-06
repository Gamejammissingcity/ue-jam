import unreal as u,json,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WarmRetroLighting';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
formal='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';pilot='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation'
views=[('01_before_reality',formal,(4900,7800,420),(5400,8500,220),0,0,0),('02_after_reality',formal,(4900,7800,420),(5400,8500,220),0,0,0),('03_before_memory',formal,(20600,7200,1150),(19100,8100,420),1,0,0),('04_after_memory',formal,(20600,7200,1150),(19100,8100,420),1,0,0),('05_before_cloud',formal,(33000,7000,2850),(33700,8000,2350),1,0,0),('06_after_cloud',formal,(33000,7000,2850),(33700,8000,2350),1,0,0)]
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap')};state=dict(i=0,map=None,at=time.monotonic(),shot=False,busy=False,start=time.monotonic())
def stage():
 name,path,p,t,w,sa,sb=views[state['i']];state['changed_map']=state['map']!=path
 if state['changed_map']:assert ed.load_level(path);state['map']=path
 for a in sc.get_all_level_actors():
  if isinstance(a,u.DirectionalLight):
   c=a.get_component_by_class(u.DirectionalLightComponent);c.set_intensity(100000 if w else 65000);c.set_editor_property('use_temperature','before' not in name);c.set_editor_property('temperature',6500 if 'before' in name else 5200 if w else 4800)
  elif isinstance(a,u.SkyLight):a.get_component_by_class(u.SkyLightComponent).set_intensity(1. if 'before' in name or w else 1.5)
  elif isinstance(a,u.PostProcessVolume):
   settings=a.get_editor_property('settings');settings.set_editor_property('override_color_saturation',True);settings.set_editor_property('color_saturation',u.Vector4(1,1,1,1.1 if w else .65));a.set_editor_property('settings',settings)
 hidden_by_source={}
 for a in sc.get_all_level_actors():
  wrong=a.actor_has_tag('Reality' if w else 'Memory')
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w else 1)
  except Exception:pass
  if isinstance(a,u.WML3Block):
   group=a.get_editor_property('stair_group')
   if group:wrong=wrong or a.get_editor_property('orientation')!=(sa if group==1 else sb)
   flag=str(a.get_editor_property('requires_flag'))
   if flag in ['L3_AnchorAActive','L3_AnchorBActive']:wrong=True
  a.set_is_temporarily_hidden_in_editor(wrong)
  hidden_by_source[a.get_name()]=wrong
 for a in sc.get_all_level_actors():
  if isinstance(a,u.WML3CloudVisual):
   source=a.get_editor_property('source');a.set_is_temporarily_hidden_in_editor(hidden_by_source.get(source.get_name(),False) if source else True)
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
 ed.editor_set_viewport_realtime(True);p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)));state.update(at=time.monotonic(),shot=False)
def tick(dt):
 if state['busy']:return
 state['busy']=True
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if time.monotonic()-state['start']>300:raise RuntimeError('watchdog')
  if not state['shot'] and elapsed>(20 if state['changed_map'] else 4):u.AutomationLibrary.take_high_res_screenshot(1440,900,str(O/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());(O/'preview.json').write_text(json.dumps(dict(maps_unchanged=True,views=[v[0] for v in views]),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('VISUAL_LAYOUT_REVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage()
 except Exception:(O/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
 finally:state['busy']=False
stage();handle=u.register_slate_post_tick_callback(tick)
