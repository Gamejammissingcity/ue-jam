"""Bind the delivered NPC color atlases to existing skeletal meshes; never save maps."""
import unreal as u,zipfile,json,hashlib,shutil,datetime
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'Artifacts/NPC-Textures';out.mkdir(parents=True,exist_ok=True)
archive=r/'npc贴图.zip'
with zipfile.ZipFile(archive) as z:
 for name in ['doctor.png','NPC2.png']:(out/name).write_bytes(z.read(name))
backup=r/'Backups/NPC-Textures'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup.mkdir(parents=True)
report=[];lib=u.MaterialEditingLibrary;assets=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
for who,filename in [('Doctor','doctor.png'),('Innkeeper','NPC2.png')]:
 meshpath=f'/Game/Art/NPC/Normalized/{who}/SK_{who}'
 meshfile=r/f'Content/Art/NPC/Normalized/{who}/SK_{who}.uasset';shutil.copy2(meshfile,backup/meshfile.name)
 task=u.AssetImportTask();task.filename=str(out/filename);task.destination_path='/Game/Art/NPC/Textures';task.destination_name='T_NPC_'+who+'_BaseColor';task.automated=True;task.replace_existing=True;task.save=True
 tools.import_asset_tasks([task]);tex=u.load_asset(task.destination_path+'/'+task.destination_name);assert isinstance(tex,u.Texture2D)
 tex.set_editor_property('srgb',True);tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT);tex.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_CHARACTER);assets.save_loaded_asset(tex)
 folder='/Game/Art/NPC/Materials';name='M_NPC_'+who;mat=u.load_asset(folder+'/'+name)
 if mat:lib.delete_all_material_expressions(mat)
 else:mat=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 mat.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);mat.set_editor_property('used_with_skeletal_mesh',True)
 sample=lib.create_material_expression(mat,u.MaterialExpressionTextureSample,-350,0);sample.set_editor_property('texture',tex);sample.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_COLOR);assert lib.connect_material_property(sample,'RGB',u.MaterialProperty.MP_BASE_COLOR)
 for prop,value,y in [(u.MaterialProperty.MP_ROUGHNESS,.85,180),(u.MaterialProperty.MP_SPECULAR,.15,260)]:
  n=lib.create_material_expression(mat,u.MaterialExpressionConstant,-350,y);n.set_editor_property('r',value);assert lib.connect_material_property(n,'',prop)
 if who=='Innkeeper':
  # A small color-matched fill keeps the face readable under the existing porch shadow.
  fill=lib.create_material_expression(mat,u.MaterialExpressionMultiply,-100,400);fill.set_editor_property('const_b',.35)
  assert lib.connect_material_expressions(sample,'RGB',fill,'A')
  exposure=lib.create_material_expression(mat,u.MaterialExpressionEyeAdaptation,-350,550)
  stable=lib.create_material_expression(mat,u.MaterialExpressionDivide,100,400)
  assert lib.connect_material_expressions(fill,'',stable,'A')
  assert lib.connect_material_expressions(exposure,'',stable,'B')
  assert lib.connect_material_property(stable,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 lib.recompile_material(mat);assert assets.save_loaded_asset(mat)
 mesh=u.load_asset(meshpath);slots=list(mesh.get_editor_property('materials'));assert len(slots)==1,(who,len(slots))
 previous=str(slots[0].material_interface);slots[0].set_editor_property('material_interface',mat);mesh.set_editor_property('materials',slots);assert assets.save_loaded_asset(mesh)
 assert mesh.get_editor_property('materials')[0].material_interface==mat
 report.append(dict(npc=who,source=filename,sha256=hashlib.sha256((out/filename).read_bytes()).hexdigest(),mesh=meshpath,material=mat.get_path_name(),texture=tex.get_path_name(),previous_material=previous))
(out/'import.json').write_text(json.dumps(dict(backup=str(backup),npcs=report),ensure_ascii=False,indent=2),encoding='utf-8')
u.SystemLibrary.quit_editor()
