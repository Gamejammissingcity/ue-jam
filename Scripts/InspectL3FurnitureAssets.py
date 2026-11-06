import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/StreetFurniture';O.mkdir(parents=True,exist_ok=True)
paths=['/Game/Art/L2/MechanismSamples/Meshes/SM_FrostedMintLantern','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001','/Game/Art/L2/Quaternius/Meshes/Props/SM_Bench'];rows=[]
for p in paths:
 m=u.load_asset(p);b=m.get_bounds()
 rows.append(dict(path=p,origin=[b.origin.x,b.origin.y,b.origin.z],size=[b.box_extent.x*2,b.box_extent.y*2,b.box_extent.z*2],slots=[dict(name=str(s.get_editor_property('imported_material_slot_name')),material=s.material_interface.get_path_name() if s.material_interface else None) for s in m.static_materials]))
mats=[]
for name in ['M_FrostedMint','M_AgedCopper','M_CreamGoldInlay','M_WarmLampCore']:
 m=u.load_asset('/Game/Art/L2/MechanismSamples/'+name)
 mats.append(dict(name=name,shading=str(m.get_editor_property('shading_model')),blend=str(m.get_editor_property('blend_mode')),expressions=[dict(type=e.get_class().get_name(),name=str(e.get_editor_property('parameter_name')) if isinstance(e,(u.MaterialExpressionScalarParameter,u.MaterialExpressionVectorParameter)) else '') for e in u.MaterialEditingLibrary.get_material_expressions(m)]))
(O/'asset-audit.json').write_text(json.dumps(dict(meshes=rows,materials=mats),indent=2));u.log('STREET_FURNITURE_ASSET_AUDIT_OK')
