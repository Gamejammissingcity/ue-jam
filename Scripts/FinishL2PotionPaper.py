import unreal as u
m=u.load_asset('/Game/Art/L2/PotionTargets/M_OldPaperSeal');assert m
m.set_editor_property('two_sided',True)
u.MaterialEditingLibrary.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m)
u.log('L2_POTION_PAPER_TWO_SIDED_OK')
