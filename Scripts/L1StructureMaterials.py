"""Dedicated matte painted materials; shared scene/source materials are never edited."""
import unreal

DEST='/Game/Art/L1/Materials/StructureRepair'
def build():
    assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);lib=unreal.MaterialEditingLibrary
    path=DEST+'/M_PaintedStructure'
    m=unreal.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_PaintedStructure',DEST,unreal.Material,unreal.MaterialFactoryNew())
    lib.delete_all_material_expressions(m);m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True)
    tex=lib.create_material_expression(m,unreal.MaterialExpressionTextureSampleParameter2D);tex.set_editor_property('parameter_name','BaseTexture')
    tex.set_editor_property('texture',unreal.load_asset('/Engine/EngineResources/WhiteSquareTexture'))
    tint=lib.create_material_expression(m,unreal.MaterialExpressionVectorParameter);tint.set_editor_property('parameter_name','Tint');tint.set_editor_property('default_value',unreal.LinearColor(1,1,1,1))
    normal=lib.create_material_expression(m,unreal.MaterialExpressionVertexNormalWS)
    custom=lib.create_material_expression(m,unreal.MaterialExpressionCustom);custom.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs=[]
    for name in ['T','C','N']:
        i=unreal.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
    custom.set_editor_property('inputs',inputs)
    custom.set_editor_property('code','float light=dot(normalize(N),normalize(float3(.58,.58,.57)))*.5+.5; float band=light<.38?.62:(light<.72?.82:1.0); return max(pow(max(T.rgb,0.001),.85)*C.rgb,0.012)*band;')
    for node,out,name in [(tex,'RGB','T'),(tint,'','C'),(normal,'','N')]:assert lib.connect_material_expressions(node,out,custom,name)
    eye=lib.create_material_expression(m,unreal.MaterialExpressionEyeAdaptation);divide=lib.create_material_expression(m,unreal.MaterialExpressionDivide)
    assert lib.connect_material_expressions(custom,'',divide,'A');assert lib.connect_material_expressions(eye,'',divide,'B')
    assert lib.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m);assert assets.save_loaded_asset(m)
    def instance(name,texture=None,color=(1,1,1)):
        p=DEST+'/MI_'+name
        mi=unreal.load_asset(p) if assets.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_'+name,DEST,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        lib.set_material_instance_parent(mi,m)
        lib.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(*color,1))
        if texture:lib.set_material_instance_texture_parameter_value(mi,'BaseTexture',unreal.load_asset(texture))
        lib.update_material_instance(mi);assert assets.save_loaded_asset(mi);return mi
    colors={'Wood':(.27,.14,.06),'Wood_Light':(.38,.24,.10),'Plaster':(.62,.53,.34),
            'RoofTiles_Red':(.31,.075,.045),'Stone_Dark':(.17,.20,.20),'Stone_Light':(.34,.37,.33),'Windows':(.055,.14,.16)}
    result={k:instance('Inn_'+k,color=v) for k,v in colors.items()}
    for key,file in [('Boat','31boat'),('Gate','31shuizha'),('Control','31controler'),('Wheel','wood')]:
        result[key]=instance(key,texture='/Game/Art/L1/Textures/T_L1_'+file)
    result['Stone']=instance('ChannelStone',color=(.29,.31,.245))
    result['Timber']=instance('Timber',color=(.32,.205,.095))
    result['Water']=instance('Water',color=(.028,.078,.085))
    return result
