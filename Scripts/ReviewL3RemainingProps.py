import unreal as u,json,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RemainingPropsAudit';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
mapfile=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';protected=hashlib.sha256(mapfile.read_bytes()).hexdigest()
original=list(sc.get_all_level_actors())
for a in original:
 wrong=a.actor_has_tag('Memory')
 try:wrong=wrong or int(a.get_editor_property('world_filter'))==1
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
def add(path,pos,label,scale=(1,1,1),material=None):
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(label);c=a.static_mesh_component;c.set_static_mesh(u.load_asset(path));c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(u.Vector(*scale))
 if material:c.set_material(0,u.load_asset(material))
 o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+pos[0]-o.x,p.y+pos[1]-o.y,p.z+pos[2]-o.z+e.z),False,False);return a
bench=add('/Game/Art/L2/Quaternius/Meshes/Props/SM_Bench',(-16000,-16000,1000),'TEMP_REVIEW_Bench')
lamp=add('/Game/Art/L2/Quaternius/Meshes/Props/SM_Lantern_Wall',(-15000,-16000,1000),'TEMP_REVIEW_Lantern')
for x in [-16000,-15000]:add('/Engine/BasicShapes/Cube',(x,-16000,985),'TEMP_REVIEW_Ground',(7,7,.15),'/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm')
views=[('01_current_bench_lamp',(2050,8050,350),(1720,8600,220)),('02_existing_bench',(-15620,-16480,1290),(-16000,-16000,1040)),('03_existing_lantern',(-14730,-16380,1250),(-15000,-16000,1070))]
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage(i):
 _,p,t=views[i];p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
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
