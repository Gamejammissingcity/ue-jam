"""Import delivered protagonist, its color atlas and eight named animation assets. Commandlet imports require -AllowCommandletRendering (not -NullRHI). Never saves maps."""
import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'Artifacts/PlayerDelivery';dest='/Game/Art/Player';tools=u.AssetToolsHelpers.get_asset_tools();lib=u.EditorAssetLibrary
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX False')
t=u.AssetImportTask();t.filename=str(out/'PlayerNormalized.fbx');t.destination_path=dest;t.destination_name='SK_Player';t.automated=True;t.replace_existing=True;t.save=True
ui=u.FbxImportUI()
for key,value in dict(import_mesh=True,import_as_skeletal=True,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,original_import_type=u.FBXImportType.FBXIT_SKELETAL_MESH,automated_import_should_detect_type=False,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False).items():ui.set_editor_property(key,value)
t.options=ui;t.factory=u.FbxFactory();tools.import_asset_tasks([t])
names=['SlideStart','SlideLoop','SlideEnd','IdlePose','Attack','Jump','Run','Walk'];animations={}
mesh=u.load_asset(dest+'/SK_Player');assert isinstance(mesh,u.SkeletalMesh)
for name in names:
 task=u.AssetImportTask();task.filename=str(out/('AN_Player_'+name+'.fbx'));task.destination_path=dest;task.destination_name='AN_Player_'+name;task.automated=True;task.replace_existing=True;task.save=True
 opts=u.FbxImportUI()
 for key,value in dict(import_mesh=False,import_as_skeletal=True,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,original_import_type=u.FBXImportType.FBXIT_SKELETAL_MESH,automated_import_should_detect_type=False,import_animations=True,import_materials=False,import_textures=False,skeleton=mesh.skeleton).items():opts.set_editor_property(key,value)
 task.options=opts;task.factory=u.FbxFactory();tools.import_asset_tasks([task])
 target=dest+'/AN_Player_'+name;a=u.load_asset(target);assert isinstance(a,u.AnimSequence),(name,task.imported_object_paths)
 a.set_editor_property('enable_root_motion',False);a.set_editor_property('force_root_lock',True);lib.save_loaded_asset(a);animations[name]={'path':target,'seconds':a.get_play_length()}
assert len(animations)==8
tex_task=u.AssetImportTask();tex_task.filename=str(out/'d.png');tex_task.destination_path=dest;tex_task.destination_name='T_Player_BaseColor';tex_task.automated=True;tex_task.replace_existing=True;tex_task.save=True;tools.import_asset_tasks([tex_task]);tex=u.load_asset(dest+'/T_Player_BaseColor');tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_CHARACTER);lib.save_loaded_asset(tex)
mat=u.load_asset(dest+'/M_Player') or tools.create_asset('M_Player',dest,u.Material,u.MaterialFactoryNew());ml=u.MaterialEditingLibrary;mat.set_editor_property('used_with_skeletal_mesh',True)
sample=ml.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR) or ml.create_material_expression(mat,u.MaterialExpressionTextureSample,-350,0);sample.set_editor_property('texture',tex);sample.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_COLOR);assert ml.connect_material_property(sample,'RGB',u.MaterialProperty.MP_BASE_COLOR)
for prop,val in [(u.MaterialProperty.MP_ROUGHNESS,.85),(u.MaterialProperty.MP_SPECULAR,.15)]:
 node=ml.get_material_property_input_node(mat,prop) or ml.create_material_expression(mat,u.MaterialExpressionConstant,-350,220);node.set_editor_property('r',val);assert ml.connect_material_property(node,'',prop)
errors=ml.recompile_material(mat);assert not errors,errors;assert lib.save_loaded_asset(mat,only_if_is_dirty=False)
mesh=u.load_asset(dest+'/SK_Player');assert isinstance(mesh,u.SkeletalMesh)
slots=list(mesh.materials)
for s in slots:s.set_editor_property('material_interface',mat)
mesh.set_editor_property('materials',slots);lib.save_loaded_asset(mesh,only_if_is_dirty=False);lib.save_directory(dest,only_if_is_dirty=True,recursive=True)
(out/'import.json').write_text(json.dumps({'mesh':mesh.get_path_name(),'materials':len(slots),'animations':animations},indent=2))
u.SystemLibrary.quit_editor()
