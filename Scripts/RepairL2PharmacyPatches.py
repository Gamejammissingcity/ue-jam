import unreal as u,json,shutil,time,traceback,math
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/PharmacyPatchRepair';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
src=(r/'Scripts/RepairL2Terraces.py').read_text(encoding='utf-8-sig');exec(src[src.index('def imp('):src.index('stone=u.load_asset')])
verts=[(-50,-50,-50),(50,-50,-50),(50,50,-50),(-50,50,-50),(-50,-50,50),(50,-50,50),(50,50,50),(-50,50,50)];faces=[(1,4,3,2),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]
panel=imp('SM_PharmacyClosedPanel',verts,faces);trim=bevel('SM_PharmacyTrimBeveled',(100,100,100))
# Exact box collision for the structural panels; visual trim remains non-colliding.
bs=panel.get_editor_property('body_setup');bs.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);ae.save_loaded_asset(panel,only_if_is_dirty=False)
g=ae.load_asset('/Game/Art/L2/Detail/Pharmacy/PCG_L2_PharmacyEnvelope');backup=out/'PCG_L2_PharmacyEnvelope.before.uasset'
if not backup.exists():shutil.copy2(r/'Content/Art/L2/Detail/Pharmacy/PCG_L2_PharmacyEnvelope.uasset',backup)
changes=[]
for node in g.nodes:
 st=node.get_settings()
 if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
 sel=st.get_editor_property('mesh_selector_parameters');entries=list(sel.get_editor_property('mesh_entries'))
 for e in entries:
  d=e.get_editor_property('descriptor');m=d.get_editor_property('static_mesh');mats=d.get_editor_property('override_materials');names=[x.get_name() for x in mats if x]
  if not m or not m.get_path_name().startswith('/Engine/BasicShapes/Cube'):continue
  if any('CollisionOnly' in x for x in names):continue
  body=d.get_editor_property('body_instance');collision=body.get_editor_property('collision_enabled')!=u.CollisionEnabled.NO_COLLISION
  replacement=panel if collision else trim
  d.set_editor_property('static_mesh',replacement);e.set_editor_property('descriptor',d);changes.append(dict(materials=names,collision=collision,mesh=replacement.get_name()))
 sel.set_editor_property('mesh_entries',entries)
assert changes;ae.save_loaded_asset(g,only_if_is_dirty=False)
v=next(a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGPharmacyEnvelope'));pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);pc.generate_local(True)
state={'at':time.monotonic()}
def tick(dt):
 if time.monotonic()-state['at']<20:return
 try:
  count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent));assert count==331,count
  assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(branches=changes,instances=count),indent=2));u.log('PHARMACY_PATCH_REPAIR_OK')
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
