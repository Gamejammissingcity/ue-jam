import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';report=json.loads((O/'import-report.json').read_text('utf8'));lib=u.MaterialEditingLibrary;ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();base='/Game/Art/L3/DeliveredPack20261106/Materials';made={}
for key,path in report['textures'].items():
 name='M_Delivered'+key;p=base+'/'+name;m=u.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,base,u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);m.set_editor_property('two_sided',False);tex=lib.create_material_expression(m,u.MaterialExpressionTextureSampleParameter2D,-450,0);tex.set_editor_property('parameter_name','BaseColorTexture');tex.set_editor_property('texture',u.load_asset(path));lib.connect_material_property(tex,'RGB',u.MaterialProperty.MP_BASE_COLOR);fill=lib.create_material_expression(m,u.MaterialExpressionMultiply,-200,170);fill.set_editor_property('const_b',1024);lib.connect_material_expressions(tex,'RGB',fill,'A');lib.connect_material_property(fill,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 for prop,val in [(u.MaterialProperty.MP_ROUGHNESS,.9),(u.MaterialProperty.MP_SPECULAR,.15)]:
  c=lib.create_material_expression(m,u.MaterialExpressionConstant);c.r=val;lib.connect_material_property(c,'',prop)
 lib.recompile_material(m);assert ae.save_loaded_asset(m);made[key]=p
(O/'materials.json').write_text(json.dumps(made,indent=2));u.log('DELIVERED_PACK_MATERIALS_READY')
