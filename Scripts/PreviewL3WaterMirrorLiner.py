"""Campaign visual prototype with a temporary non-colliding pool liner."""
import unreal as u,time,json,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
protected=json.loads((OUT/'campaign-hashes.json').read_text());waters=[bylabel['L3Art_ArchiveReturn_Water'],bylabel['L3Art_M9_Water']]
saved=[a.static_mesh_component.get_material(0) for a in waters]
m=u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/MI_L3WaterMirror_Available')
liner_mat=u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Mirror');cylinder=u.load_asset('/Engine/BasicShapes/Cylinder')
liners=[]
for a in waters:
 a.static_mesh_component.set_material(0,m)
 p=a.get_actor_location();s=a.get_actor_scale3d();o,e=a.get_actor_bounds(False);top=o.z+e.z
 liner=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(p.x,p.y,top-.8),a.get_actor_rotation())
 liner.set_actor_label('WaterSample_TemporaryLiner_'+a.get_actor_label());liner.set_actor_scale3d(u.Vector(s.x,s.y,.005));liner.set_actor_enable_collision(False)
 c=liner.static_mesh_component;c.set_static_mesh(cylinder);c.set_material(0,liner_mat);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 liners.append(liner)
for a in actors:
 wrong=a.actor_has_tag('Reality')
 try:wrong=wrong or a.get_editor_property('world_filter')==0
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
ed.editor_set_viewport_realtime(True);ed.editor_set_game_view(True)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 120']:u.SystemLibrary.execute_console_command(world,cmd)
p=u.Vector(23400,3800,2540);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(23200,4200,2290)))
state=dict(at=time.monotonic(),capture=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['capture'] and elapsed>18:
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/'11_L3_lined_sample.png'));state.update(capture=True,at=time.monotonic())
  elif state['capture'] and elapsed>3:
   for a,mat in zip(waters,saved):a.static_mesh_component.set_material(0,mat)
   for a in liners:scene.destroy_actor(a)
   assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
   report=json.loads((OUT/'L3-preview-audit.json').read_text())
   report['liner_prototype']='A thin NoCollision cosmetic disk below the water hides the submerged door-frame sill; reuses MI_Mirror. Preview-only actors were destroyed. No campaign map save.'
   report['liner_extra_draws_per_pool']=1
   (OUT/'L3-preview-audit.json').write_text(json.dumps(report,indent=2))
   u.unregister_slate_post_tick_callback(handle);u.log('L3_WATER_LINER_PREVIEW_OK');u.SystemLibrary.quit_editor()
 except Exception:
  (OUT/'L3-liner-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
