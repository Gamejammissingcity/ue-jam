import unreal as u,json
from pathlib import Path
lib=u.MaterialEditingLibrary;rows=[]
for path in ['/Game/Art/L2/Quaternius/Materials/M_Props_MI_Trim_Furniture','/Game/Art/L2/Quaternius/Materials/M_Village_MI_WoodTrim','/Game/Art/L2/Quaternius/Materials/M_Village_MI_Vine','/Game/Art/L2/Atmosphere/M_Haze_M_Village_MI_Vine','/Game/Art/L2/UserPack/Materials/M_WellAtlas']:
 m=u.load_asset(path)
 for e in lib.get_material_expressions(m):
  if isinstance(e,(u.MaterialExpressionDesaturation,u.MaterialExpressionMultiply)):
   names=[str(x) for x in lib.get_material_expression_input_names(e)];rows.append(dict(material=path,node=e.get_name(),class_name=e.get_class().get_name(),inputs=names,connected=[x.get_name() if x else None for x in lib.get_inputs_for_material_expression(m,e)]))
(Path(u.Paths.project_dir())/'Artifacts/L2-material-link-check.json').write_text(json.dumps(rows,indent=2))
