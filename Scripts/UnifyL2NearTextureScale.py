import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
def mat(name):
 path='/Game/Art/L2/Detail/Materials/'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else tools.create_asset(name,'/Game/Art/L2/Detail/Materials',u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m);return m
m=mat('M_TerraceStone_World200cm');wp=lib.create_material_expression(m,u.MaterialExpressionWorldPosition);normal=lib.create_material_expression(m,u.MaterialExpressionVertexNormalWS);tex=lib.create_material_expression(m,u.MaterialExpressionTextureObject);tex.texture=u.load_asset('/Game/Art/L2/Town/Textures/T_UnevenBrick_BaseColor');code=lib.create_material_expression(m,u.MaterialExpressionCustom);code.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3);ins=[]
for name,node in [('P',wp),('N',normal),('Tex',tex)]:
 i=u.CustomInput();i.set_editor_property('input_name',name);ins.append(i)
code.set_editor_property('inputs',ins)
for name,node in [('P',wp),('N',normal),('Tex',tex)]:lib.connect_material_expressions(node,'',code,name)
code.set_editor_property('code','float3 w=pow(abs(N),4);w/=max(dot(w,float3(1,1,1)),.001);float3 c=Texture2DSample(Tex,TexSampler,P.yz/200).rgb*w.x+Texture2DSample(Tex,TexSampler,P.xz/200).rgb*w.y+Texture2DSample(Tex,TexSampler,P.xy/200).rgb*w.z;return c*float3(.76,.81,.88);');lib.connect_material_property(code,'',u.MaterialProperty.MP_BASE_COLOR);rough=lib.create_material_expression(m,u.MaterialExpressionConstant);rough.r=.96;lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);ae.save_loaded_asset(m,only_if_is_dirty=False)
roof=mat('M_PharmacyRoof_TileScale');uv=lib.create_material_expression(roof,u.MaterialExpressionTextureCoordinate);uv.u_tiling=2.8;uv.v_tiling=3;sample=lib.create_material_expression(roof,u.MaterialExpressionTextureSample);sample.texture=u.load_asset('/Game/Art/L2/Quaternius/Textures/Village/T_RoundTiles_BaseColor');lib.connect_material_expressions(uv,'',sample,'UVs');lib.connect_material_property(sample,'RGB',u.MaterialProperty.MP_BASE_COLOR);r=lib.create_material_expression(roof,u.MaterialExpressionConstant);r.r=.95;lib.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(roof);ae.save_loaded_asset(roof,only_if_is_dirty=False)
changed=[]
for a in sub.get_all_level_actors():
 if a.actor_has_tag('L2Priority23') and a.get_actor_label().startswith(('L2P23_StoneTerrace','L2P23_TerraceCap','L2P23_Doorstep')):a.static_mesh_component.set_material(0,m);changed.append(a.get_actor_label())
 if a.get_actor_label()=='L2Art_Roof':
  c=a.static_mesh_component
  for i in range(c.get_num_materials()):c.set_material(i,roof)
assert ls.save_current_level();(R/'SourceArt/L2/Priority23/texture-scale-report.json').write_text(json.dumps(dict(stone_world_tile_cm=200,terrace_parts=len(changed),pharmacy_roof_uv=[2.8,3.0])));u.log('L2_TEXTURE_SCALE_OK '+str(len(changed)))
