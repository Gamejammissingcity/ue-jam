"""Create the L3 seal-chain Niagara system; does not alter any map or layout."""
import unreal
from pathlib import Path
from datetime import datetime
import shutil

# Dedicated, texture-free ribbon material keeps the chain visible regardless of
# the engine template's UV/opacity curves. No map or teammate material is edited.
material_path='/Game/WaterMirrorTown/Effects/M_SealChain'
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
library=unreal.MaterialEditingLibrary
material=unreal.load_asset(material_path) if assets.does_asset_exist(material_path) else None
if material:
    source=Path(unreal.Paths.project_dir())/'Content/WaterMirrorTown/Effects/M_SealChain.uasset'
    backup=Path(unreal.Paths.project_dir())/'Backups'/('SealMaterial-'+datetime.now().strftime('%Y%m%d-%H%M%S'))
    backup.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,backup/source.name)
else:
    material=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_SealChain','/Game/WaterMirrorTown/Effects',unreal.Material,unreal.MaterialFactoryNew())
assert material
library.delete_all_material_expressions(material)
material.set_editor_property('blend_mode',unreal.BlendMode.BLEND_ADDITIVE)
material.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
material.set_editor_property('two_sided',True)
library.set_material_usage(material,unreal.MaterialUsage.MATUSAGE_NIAGARA_RIBBONS)
color=library.create_material_expression(material,unreal.MaterialExpressionConstant3Vector,-200,0)
color.set_editor_property('constant',unreal.LinearColor(.25,1.5,4,1))
opacity=library.create_material_expression(material,unreal.MaterialExpressionConstant,-200,160)
opacity.set_editor_property('r',1.)
# L3 uses bright physical lighting with a -14 exposure compensation. Keep the
# magical chain readable independently of that scene exposure, like the L1 flow.
eye=library.create_material_expression(material,unreal.MaterialExpressionEyeAdaptation,-200,-160)
exposed=library.create_material_expression(material,unreal.MaterialExpressionDivide,0,0)
assert library.connect_material_expressions(color,'',exposed,'A')
assert library.connect_material_expressions(eye,'',exposed,'B')
assert library.connect_material_property(exposed,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
assert library.connect_material_property(opacity,'',unreal.MaterialProperty.MP_OPACITY)
library.recompile_material(material)
assert assets.save_loaded_asset(material)

asset_path = '/Game/WaterMirrorTown/Effects/NS_SealChain'
assert unreal.WML3MazeDirector.build_seal_effect_asset(), 'L3 seal Niagara creation failed; inspect the Unreal log'
effect = unreal.load_asset(asset_path)
assert isinstance(effect, unreal.NiagaraSystem), asset_path
assert unreal.EditorAssetLibrary.does_asset_exist(asset_path), asset_path
unreal.log('L3_SEAL_NIAGARA_ASSET_READY ' + asset_path)
