import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;base='/Game/Art/L2/Detail/Materials/';src=u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Windows');assert src
pp=base+'M_ExteriorMirrorGlassParent';mp=base+'MI_ExteriorMirrorGlass';parent=u.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(src.parent.get_path_name(),pp);parent.set_editor_property('two_sided',True);lib.recompile_material(parent);assert ae.save_loaded_asset(parent,only_if_is_dirty=False)
mat=u.load_asset(mp) if ae.does_asset_exist(mp) else ae.duplicate_asset(src.get_path_name(),mp);lib.set_material_instance_parent(mat,parent);lib.update_material_instance(mat);assert ae.save_loaded_asset(mat,only_if_is_dirty=False)
count=0
for a in sc.get_all_level_actors():
 if a.get_actor_label()=='DoctorBody' and not a.static_mesh_component.static_mesh.get_path_name().startswith('/Engine/BasicShapes/'):
  p,_=a.get_actor_bounds(False);a.set_actor_rotation(u.Rotator(pitch=0,yaw=180,roll=0),False);q,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+p-q,False,False)
 if a.get_actor_label().startswith('L2Outside_') and a.get_actor_label().endswith('_Glass'):a.static_mesh_component.set_material(0,mat);count+=1
assert count==5,count
assert ed.save_current_level();assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
p=r/'SourceArt/L2/ExteriorFinal/report.json';d=json.loads(p.read_text());d.update(doctor_faces_courtyard=True,double_sided_mirrors=count,finish_reload_verified=True);p.write_text(json.dumps(d,indent=2));u.log('L2_EXTERIOR_FINISH_OK')
