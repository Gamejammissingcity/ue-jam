import unreal as u,json,math,time,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/RoofClosure'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in actors};report=json.loads((OUT/'report.json').read_text());mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
def camera(p,t):
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
def local(old,x,y,z):
 p=old.get_actor_location();s=old.get_actor_scale3d();a=math.radians(old.get_actor_rotation().yaw);return (p.x+math.cos(a)*x*s.x-math.sin(a)*y*s.y,p.y+math.sin(a)*x*s.x+math.cos(a)*y*s.y,p.z+z*s.z)
views=[]
for index in [1,2,3,6]:
 row=next(r for r in report['repairs'] if r['mesh'].endswith('SM_L3RoofBacking%02d'%index))
 old=by[row['source_actor']];wy=[400,400,400,350,600,400,400,350][index];eave=[1080,900,1390,1580,1150,970,1250,1650][index]
 p=local(old,120,wy+1000,eave+260);t=local(old,0,wy,eave+150);memory=old.actor_has_tag('Memory')
 views.extend([(str(index)+'_before',memory,p,t,row['actor'],False),(str(index)+'_after',memory,p,t,row['actor'],True)])
views.extend([('archive_after',True,(24400,6800,3900),(22000,4800,3420),'L3RoofClosure_L3ArchiveClosure_ContinuousRoof',True),('street_after',False,(6150,7350,850),(5400,8500,450),None,True)])
views=[v for v in views if v[0] in ['3_after','archive_after','street_after']]
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage(i):
 name,memory,p,t,label,on=views[i]
 for a in actors:
  tags=[str(v) for v in a.tags];wrong=('Reality' if memory else 'Memory') in tags
  try:w=a.get_editor_property('world_filter');wrong=wrong or w==(0 if memory else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 if label:by[label].set_is_temporarily_hidden_in_editor(not on)
 camera(p,t)
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(20 if state['i']==0 else 3):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==protected
    (OUT/'preview.json').write_text(json.dumps(dict(views=[v[0] for v in views],map_unchanged=True),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('ROOF_CLOSURE_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(at=time.monotonic(),shot=False)
 except Exception:
  (OUT/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
