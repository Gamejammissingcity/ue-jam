"""Add a subtle color-matched shadow fill to the innkeeper only. Never save maps."""
import unreal as u,shutil,datetime,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'Artifacts/NPC-Brightness';out.mkdir(parents=True,exist_ok=True)
backup=r/'Backups/NPC-Brightness'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup.mkdir(parents=True)
shutil.copy2(r/'Content/Art/NPC/Materials/M_NPC_Innkeeper.uasset',backup/'M_NPC_Innkeeper.uasset')
try:
 lib=u.MaterialEditingLibrary;mat=u.load_asset('/Game/Art/NPC/Materials/M_NPC_Innkeeper');assert mat
 sample=lib.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR);assert sample
 fill=lib.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
 stable=fill if isinstance(fill,u.MaterialExpressionDivide) else None
 if stable:fill=lib.get_inputs_for_material_expression(mat,stable)[0]
 if fill is None:fill=lib.create_material_expression(mat,u.MaterialExpressionMultiply,-100,400)
 assert isinstance(fill,u.MaterialExpressionMultiply)
 fill.set_editor_property('const_b',.35)
 assert lib.connect_material_expressions(sample,'RGB',fill,'A')
 exposure=lib.get_inputs_for_material_expression(mat,stable)[1] if stable else lib.create_material_expression(mat,u.MaterialExpressionEyeAdaptation,-350,550)
 if stable is None:stable=lib.create_material_expression(mat,u.MaterialExpressionDivide,100,400)
 assert lib.connect_material_expressions(fill,'',stable,'A')
 assert lib.connect_material_expressions(exposure,'',stable,'B')
 assert lib.connect_material_property(stable,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 lib.recompile_material(mat);assert u.EditorAssetLibrary.save_loaded_asset(mat)
 (out/'material.json').write_text(json.dumps({'fill':.35,'backup':str(backup),'material':mat.get_path_name()},indent=2))
finally:u.SystemLibrary.quit_editor()
