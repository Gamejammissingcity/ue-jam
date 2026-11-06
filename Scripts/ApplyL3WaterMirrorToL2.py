import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/WaterMirrorFromL3';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
aa=list(sc.get_all_level_actors());names=['L2Final_ReturnMirrorGlass','L2Outside_Visual_M3_Glass','L2Outside_Visual_CloudEntry_Glass','L2Outside_Visual_CloudMidReturn_Glass','L2Outside_Visual_CloudMidReenter_Glass','L2Outside_Visual_CloudFold_Glass'];targets=[a for a in aa if a.get_actor_label() in names];assert len(targets)==6

def state(a):
 t=a.get_actor_transform();q=a.get_actor_rotation();d=dict(pose=[*t.translation.to_tuple(),q.pitch,q.yaw,q.roll,*t.scale3d.to_tuple()],tags=[str(x) for x in a.tags],collision=a.get_actor_enable_collision())
 if isinstance(a,u.StaticMeshActor):
  c=a.static_mesh_component;d.update(mesh=c.static_mesh.get_path_name() if c.static_mesh else None,profile=str(c.get_collision_profile_name()),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())])
 return d
before={a.get_name():state(a) for a in aa};(out/'before.json').write_text(json.dumps(before,indent=2))
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
src='/Game/Art/L3/WaterMirrorPrototype/Materials/MI_L3StylizedWater_Available';assert u.load_asset(src)
dst='/Game/Art/L2/WaterMirror/MI_L2WaterMirror_FromL3';mi=u.load_asset(dst) if ae.does_asset_exist(dst) else ae.duplicate_asset(src,dst);assert mi
ov=mi.get_editor_property('base_property_overrides');ov.set_editor_property('override_two_sided',True);ov.set_editor_property('two_sided',True);mi.set_editor_property('base_property_overrides',ov)
u.MaterialEditingLibrary.update_material_instance(mi);assert ae.save_loaded_asset(mi)
t=u.AssetImportTask();t.filename=str(out/'SM_L2OvalMirrorGlass_UV.obj');t.destination_path='/Game/Art/L2/Detail/Meshes';t.destination_name='SM_L2OvalMirrorGlass';t.automated=True;t.save=True;t.replace_existing=True;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);assert t.imported_object_paths
for a in targets:a.static_mesh_component.set_material(0,mi)
for a in aa:
 b=before[a.get_name()];v=state(a)
 if a in targets:b=dict(b);b['materials']=v['materials']
 assert b==v,a.get_actor_label()
assert ed.save_current_level();assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
new=list(sc.get_all_level_actors());assert len(new)==len(aa)
for a in new:
 b=before[a.get_name()];v=state(a)
 if a.get_actor_label() in names:
  assert v['materials'][0].startswith(dst);b=dict(b);b['materials']=v['materials']
 assert b==v,a.get_actor_label()
report=dict(source=src,target=dst,mirrors=names,actor_count=len(new),reload_verified=True,two_sided=mi.get_editor_property('base_property_overrides').get_editor_property('two_sided'),exposure=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,'ExposureScale'),fixed_time=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,'UseFixedTime'))
(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_L3_WATER_MIRROR_OK')
