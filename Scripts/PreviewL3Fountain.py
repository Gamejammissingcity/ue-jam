import unreal as u,json,time,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainApply'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
actors=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in actors};fx=by['L3Art_Fountain_WaterEffects'];water=by['FountainWater']
components={c.get_name():c for c in fx.get_components_by_class(u.StaticMeshComponent)}
mids={k:c.create_dynamic_material_instance(0,c.get_material(0)) for k,c in components.items()}
for d in mids.values():d.set_scalar_parameter_value('UseFixedTime',1);d.set_scalar_parameter_value('FixedTime',1.4)
for a in actors:
 wrong='Memory' in [str(t) for t in a.tags]
 try:wrong=wrong or a.get_editor_property('world_filter')==1
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
views=[('01_L3_full',1,True,(6150,7350,740),(5400,8500,235)),('02_L3_close',1,True,(5920,7890,480),(5400,8500,240)),('03_L3_rising',.4,True,(6050,7700,600),(5400,8500,170)),('04_L3_idle',0,False,(6050,7700,600),(5400,8500,170))]
def stage(i):
 _,progress,on,p,t=views[i];rise=70*progress;fx.set_is_temporarily_hidden_in_editor(not on);water.set_is_temporarily_hidden_in_editor(not on)
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
 water.set_actor_location(u.Vector(5400,8500,25+rise),False,False)
 mids['LowerFall'].set_scalar_parameter_value('WaterRiseCm',rise);components['Splash'].set_relative_location(u.Vector(0,0,rise),False,False)
 for k,c in components.items():
  if k.startswith('BaseRipple'):c.set_relative_location(u.Vector(0,0,rise),False,False)
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(20 if state['i']==0 else 5):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==protected
    (OUT/'preview.json').write_text(json.dumps(dict(map_unchanged=True,views=[v[0] for v in views]),indent=2))
    u.unregister_slate_post_tick_callback(handle);u.log('L3_FOUNTAIN_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(shot=False,at=time.monotonic())
 except Exception:
  (OUT/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
