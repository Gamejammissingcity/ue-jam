import unreal as u
m=u.load_asset('/Game/Art/L3/ColorStyle/M_L3WellPainted');lib=u.MaterialEditingLibrary
p=lib.create_material_expression(m,u.MaterialExpressionWorldPosition)
for e in lib.get_material_expressions(m):
 if isinstance(e,u.MaterialExpressionTransformPosition):assert lib.connect_material_expressions(p,'',e,'')
lib.recompile_material(m);assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(m);u.log('L3_WELL_INPUT_FIXED')
