import unreal as u,json,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/ArchiveMechanismAudit';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
mapfile=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
original=list(sc.get_all_level_actors())
for a in original:
 wrong=a.actor_has_tag('Memory')
 try:wrong=wrong or int(a.get_editor_property('world_filter'))==1
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
views=[('01_west_east_evidence',(22000,3550,2530),(22000,4700,2440),1),('02_market_anchor',(21800,3950,2530),(22000,3200,2440),1),('03_map',(22000,4350,2590),(22000,5100,2460),1),('04_mirrors',(23400,3650,2570),(23000,4080,2380),1)]
ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage(i):
 _,p,t,w=views[i]
 for a in original:
  wrong=a.actor_has_tag('Reality' if w else 'Memory')
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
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
