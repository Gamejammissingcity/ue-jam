import unreal,json
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/'Artifacts/FinalIntegration'
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX False')
report=[]
for filename,name in [('NPChotel.fbx','Innkeeper'),('npc doctor.fbx','Doctor')]:
 task=unreal.AssetImportTask();task.filename=str(out/'NPC/Normalized'/filename);task.destination_path='/Game/Art/NPC/Normalized/'+name;task.destination_name='SK_'+name;task.automated=True;task.replace_existing=True;task.save=True
 ui=unreal.FbxImportUI();ui.set_editor_property('import_mesh',True);ui.set_editor_property('import_as_skeletal',True);ui.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_SKELETAL_MESH);ui.set_editor_property('original_import_type',unreal.FBXImportType.FBXIT_SKELETAL_MESH);ui.set_editor_property('automated_import_should_detect_type',False);ui.set_editor_property('import_animations',True);ui.set_editor_property('import_materials',False);ui.set_editor_property('import_textures',False);ui.set_editor_property('create_physics_asset',False)
 ui.skeletal_mesh_import_data.set_editor_property('import_uniform_scale',1.0)
 task.options=ui;task.factory=unreal.FbxFactory();unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 unreal.EditorAssetLibrary.save_directory(task.destination_path,only_if_is_dirty=False,recursive=True)
 entries=[]
 for path in unreal.EditorAssetLibrary.list_assets(task.destination_path,recursive=True):
  a=unreal.load_asset(path);entry={'path':path,'class':a.get_class().get_name()}
  if isinstance(a,unreal.AnimSequence):entry['duration']=a.get_play_length()
  if isinstance(a,unreal.SkeletalMesh):entry['materials']=[str(v.material_interface) for v in a.materials]
  entries.append(entry)
 report.append({'npc':name,'assets':entries})
(out/'npc-normalized-import.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
