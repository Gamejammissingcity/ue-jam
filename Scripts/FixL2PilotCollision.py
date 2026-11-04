import unreal as u
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();se=u.get_editor_subsystem(u.StaticMeshEditorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
for kind in ['grass','road']:
 m=u.load_asset('/Game/Art/L2/VegetationPilot/Meshes/SM_Pilot_'+kind)
 u.log('PILOT_SECTION_BEFORE '+kind+' '+str(se.is_section_collision_enabled(m,0,0)))
 se.enable_section_collision(m,True,0,0);se.add_simple_collisions(m,u.ScriptCollisionShapeType.BOX);se.remove_collisions(m)
 assert se.is_section_collision_enabled(m,0,0)
 assert ae.save_loaded_asset(m,only_if_is_dirty=False)
u.SystemLibrary.quit_editor()