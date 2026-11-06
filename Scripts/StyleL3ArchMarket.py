"""Readability pass using existing L2 atlas textures and the shared painted-style parent."""
import ast,json
from pathlib import Path
import unreal as u
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L3/ArchMarket';scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((r/'Scripts/ApplyL3ReusableArt.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'helpers','exec'))
actors=list(scene.get_all_level_actors());protected={a.get_name():sig(a) for a in actors if not a.actor_has_tag('L3_ArchMarket')}
parent=u.load_asset('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure');assert parent
materials={}
for name,texture in [('Stone','/Game/Art/L2/Quaternius/Textures/Village/T_RockTrim_BaseColor'),('Wood','/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Furniture_BaseColor'),('Metal','/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Metal_BaseColor')]:
 path='/Game/Art/L3/ArchMarket/Materials/MI_Painted'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('MI_Painted'+name,'/Game/Art/L3/ArchMarket/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 t=u.load_asset(texture);assert t,texture;lib.set_material_instance_parent(m,parent);lib.set_material_instance_texture_parameter_value(m,'BaseTexture',t);lib.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(1,1,1,1));lib.update_material_instance(m);assert ae.save_loaded_asset(m);materials[name]=m
count=0
for a in actors:
 if not a.actor_has_tag('L3_ArchMarket'):continue
 c=a.static_mesh_component
 for i in range(c.get_num_materials()):
  old=c.get_material(i);name=old.get_name().lower()
  key='Stone' if c.static_mesh.get_name()=='SM_Prop_Brick1' else 'Wood' if 'trim_furniture' in name else 'Metal' if 'trim_metal' in name else None
  if key:c.set_material(i,materials[key]);count+=1
assert all(sig(a)==protected[a.get_name()] for a in actors if not a.actor_has_tag('L3_ArchMarket'))
assert ed.save_current_level()
report=json.loads((out/'report.json').read_text());report['painted_materials']={k:v.get_path_name() for k,v in materials.items()};report['readability_material_slots_updated']=count;(out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_ARCH_MARKET_PAINTED_STYLE_OK')
