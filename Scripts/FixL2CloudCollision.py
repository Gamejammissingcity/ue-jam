import unreal as u,json,shutil,datetime
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'Artifacts/CloudCollisionFix';out.mkdir(parents=True,exist_ok=True)
b=r/'Backups/CloudCollisionFix'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');b.mkdir(parents=True)
for rel in ['Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap','Content/Art/L2/CloudSample/SM_CloudPlatformSample.uasset']:
 shutil.copy2(r/rel,b/Path(rel).name)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
mesh=u.load_asset('/Game/Art/L2/CloudSample/SM_CloudPlatformSample')
mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
assert u.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False)
changes=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if c.static_mesh!=mesh:continue
  # These are actual platform surfaces, not cloud-sea scenery.
  label=a.get_actor_label()
  assert isinstance(a,u.WML2CloudPiece) or label.startswith(('CloudPlatform_','CloudSample_','CloudTrim_')),(label,'Unexpected cloud owner')
  c.set_collision_profile_name('BlockAll');c.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
  c.set_editor_property('generate_overlap_events',False)
  a.tags=[t for t in a.tags if str(t)!='NoCollision'];a.set_actor_enable_collision(True)
  changes.append(label+'/'+c.get_name())
assert changes
# The final descending set needs time for four full jumps plus landing, at normal frame rates.
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.WML2CloudPiece) and str(a.id) in ['TimedB1','TimedB2','TimedB3','TimedB4']:
  a.set_editor_property('duration',max(a.duration,16.0))
assert ls.save_current_level()
(out/'applied.json').write_text(json.dumps({'backup':str(b),'clouds':changes,'count':len(changes)},indent=2))
u.SystemLibrary.quit_editor()
