import unreal as u,json
from pathlib import Path
lib=u.MaterialEditingLibrary;ae=u.get_editor_subsystem(u.EditorAssetSubsystem);fixed=[]
paths=['/Game/Art/L2/Quaternius/Materials/M_Props_MI_Trim_Furniture','/Game/Art/L2/Quaternius/Materials/M_Village_MI_WoodTrim','/Game/Art/L2/Quaternius/Materials/M_Village_MI_Vine','/Game/Art/L2/Atmosphere/M_Haze_M_Village_MI_Vine','/Game/Art/L2/UserPack/Materials/M_WellAtlas']
for path in paths:
 m=u.load_asset(path);nodes=list(lib.get_material_expressions(m));output=lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR);ds=lib.get_inputs_for_material_expression(m,output)[0];assert isinstance(ds,u.MaterialExpressionDesaturation),path
 source_name='MaterialExpressionCustom_0' if '/Atmosphere/' in path else 'MaterialExpressionMultiply_0' if path.endswith('M_Village_MI_WoodTrim') else 'MaterialExpressionTextureSample_0';src=next(e for e in nodes if e.get_name()==source_name)
 assert lib.connect_material_expressions(src,'RGB' if isinstance(src,u.MaterialExpressionTextureSample) else '',ds,''),(path,source_name)
 assert lib.get_inputs_for_material_expression(m,ds)[0]==src,path
 for e in nodes:
  if isinstance(e,u.MaterialExpressionDesaturation) and e!=ds:lib.delete_material_expression(m,e)
 lib.recompile_material(m);assert ae.save_loaded_asset(m,only_if_is_dirty=False);fixed.append(path)
r=Path(u.Paths.project_dir());(r/'SourceArt/L2/ColorConsistency/material-link-repair.json').write_text(json.dumps(dict(fixed=fixed,input_connections_verified=True),indent=2));u.log('L2_MATERIAL_LINK_REPAIR_OK')
