import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/GroundTransition';O.mkdir(parents=True,exist_ok=True);lib=u.MaterialEditingLibrary
paths=['/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm','/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow_Parent','/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow','/Game/Art/L2/Detail/Materials/M_RoadEdge_MudMoss']
rows=[]
for path in paths:
 m=u.load_asset(path);assert m
 row=dict(path=path,type=m.get_class().get_name())
 for p in ['shading_model','blend_mode','two_sided','parent']:
  try:row[p]=str(m.get_editor_property(p))
  except Exception:pass
 if isinstance(m,u.Material):
  expr=[]
  for e in lib.get_material_expressions(m):
   d=dict(type=e.get_class().get_name(),name=e.get_name())
   for p in ['r','g','b','a','constant','parameter_name','default_value','texture','code','function','function_name','scale','levels','noise_function','quality','output_type','speed_x','speed_y','material_function']:
    try:d[p]=str(e.get_editor_property(p))
    except Exception:pass
   expr.append(d)
  row['expressions']=expr
  row['outputs']={str(p):str(lib.get_material_property_input_node(m,p)) for p in [u.MaterialProperty.MP_BASE_COLOR,u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_NORMAL,u.MaterialProperty.MP_ROUGHNESS]}
 rows.append(row)
methods={x:getattr(lib,x).__doc__ for x in dir(lib) if any(k in x for k in ['duplicate_material_expression','get_inputs_for_material_expression','get_material_instance_scalar','get_material_instance_vector','get_material_expression_input_names'])}
(O/'material-audit.json').write_text(json.dumps(dict(materials=rows,methods=methods),indent=2));u.log('GROUND_TRANSITION_MATERIAL_AUDIT_OK')
