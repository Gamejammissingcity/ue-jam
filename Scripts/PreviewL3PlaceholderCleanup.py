import unreal as u,json,ast,hashlib,time,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/PlaceholderCleanup'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in actors}
name='L3Art_Fountain_Nozzle'
if name not in by:
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(5400,8500,472));a.set_actor_label(name);a.set_folder_path('L3/Art/Mechanisms/Fountain')
 c=a.static_mesh_component;c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cylinder'));c.set_material(0,by['L3Art_Fountain_Finial'].static_mesh_component.get_material(0));c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_cast_shadow(False);a.set_actor_scale3d(u.Vector(.16,.16,.96));a.set_actor_enable_collision(False);a.tags=[u.Name('Reality'),u.Name('NoCollision')];assert ed.save_current_level()
actors=list(sc.get_all_level_actors());byname={a.get_name():a for a in actors}
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<placeholder signature>','exec'))
def canonical(v):
 if isinstance(v,float):return round(v,4)
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v
before=json.loads((OUT/'protected-before.json').read_text())
assert len(actors)==len(before)+1
for key,old in before.items():assert canonical(signature(byname[key]))==canonical(old),key
report=json.loads((OUT/'report.json').read_text())
for row in report['hidden']:
 c=byname[row['object']].get_component_by_class(u.StaticMeshComponent);assert not c.is_visible() and not c.get_editor_property('cast_shadow'),row['label']
report.update(readback_verified=True,original_actors_verified=len(before),actor_count=len(actors),added_nozzle=name,map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest())
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
for a in actors:
 wrong='Memory' in [str(t) for t in a.tags]
 try:wrong=wrong or a.get_editor_property('world_filter')==1
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True)
p=u.Vector(6150,7350,740);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(5400,8500,235)))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
state=dict(at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();t=time.monotonic()-state['at']
  if not state['shot'] and t>20:
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/'01_L3_after_cleanup.png'));state.update(at=time.monotonic(),shot=True)
  elif state['shot'] and t>3:
   u.unregister_slate_post_tick_callback(handle);u.log('PLACEHOLDER_CLEANUP_READBACK_PREVIEW_OK');u.SystemLibrary.quit_editor()
 except Exception:
  (OUT/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
