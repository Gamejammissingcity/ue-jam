import unreal,json
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();out=r/'SourceArt/L1/TGJ_L1_20261101/WaterwheelTerrain';ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
options=unreal.FbxImportUI();options.import_mesh=True;options.import_as_skeletal=False;options.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;options.automated_import_should_detect_type=False;options.import_materials=False;options.import_textures=False
options.static_mesh_import_data.combine_meshes=True;options.static_mesh_import_data.auto_generate_collision=False;options.static_mesh_import_data.import_mesh_lods=False
options.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.OBJ 0')
t=unreal.AssetImportTask();t.filename=str(out/'SM_L1_WaterwheelTerrain.obj');t.destination_path='/Game/Art/L1/Meshes/Terrain';t.destination_name='SM_L1_WaterwheelTerrain';t.automated=True;t.save=True;t.replace_existing=True;t.options=options
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);mesh=ae.load_asset('/Game/Art/L1/Meshes/Terrain/SM_L1_WaterwheelTerrain');assert mesh
assert ae.save_loaded_asset(mesh)
b=mesh.get_bounds();data=dict(origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z],paths=list(t.imported_object_paths));(out/'import-audit.json').write_text(json.dumps(data,indent=2));unreal.log('TERRAIN_IMPORT_OK '+json.dumps(data))
export=unreal.AssetExportTask();export.object=mesh;export.filename=str(r/'Artifacts/terrain-roundtrip.obj');export.automated=True;export.prompt=False;export.replace_identical=True
unreal.Exporter.run_asset_export_task(export)
