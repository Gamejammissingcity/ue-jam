import unreal as u,json,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
formal='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';pilot='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation'
views=[('01_hub_front',formal,(19800,7450,420),(19250,8000,175),1),('02_hub_side',formal,(18800,7700,380),(19300,8000,175),1),('03_reality_fountain',formal,(5100,7450,300),(5400,8000,180),0),('04_roof_pair',formal,(8100,3900,2600),(8000,4600,2370),0),('05_cloud_pair',formal,(37400,4200,3250),(38100,5000,2940),1),('06_target',formal,(32320,7900,2210),(32000,8350,1985),1),('07_archive',formal,(22000,3550,2530),(22000,4700,2440),1),('08_pilot_front',pilot,(19800,7450,420),(19250,8000,175),1)]
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap')};state=dict(i=0,map=None,at=time.monotonic(),shot=False,busy=False,start=time.monotonic())
def stage():
 name,path,p,t,w=views[state['i']];state['changed_map']=state['map']!=path
 if state['changed_map']:assert ed.load_level(path);state['map']=path
 for a in sc.get_all_level_actors():
  wrong=a.actor_has_tag('Reality' if w else 'Memory')
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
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
