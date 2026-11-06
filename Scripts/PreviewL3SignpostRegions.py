import unreal as u,json,time,hashlib,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SignpostApply';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in actors};report=json.loads((O/'report.json').read_text());mapfile=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
views=[]
for content in ['C0 CLOUD ENTRY','M2 MIRROR ALLEYS']:
 row=next(x for x in report['signs'] if x['text']==content);b=by[row['board']];o,e=b.get_actor_bounds(False);views.append((content,(o.x+100,o.y-max(750,e.x*3),o.z+120),(o.x,o.y,o.z-120)))
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
for a in actors:
 wrong=a.actor_has_tag('Reality')
 try:wrong=wrong or int(a.get_editor_property('world_filter'))==0
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
def stage(i):
 _,p,t=views[i];p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(20 if state['i']==0 else 4):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(O/(views[state['i']][0].replace(' ','_')+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==protected
    (O/'region-preview.json').write_text(json.dumps(dict(map_unchanged=True,views=[x[0] for x in views]),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('L3_SIGN_REGION_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(at=time.monotonic(),shot=False)
 except Exception:
  (O/'region-preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
