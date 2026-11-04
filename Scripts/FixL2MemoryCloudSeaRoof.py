"""Keep memory cloud sea visible from above without an opaque roof over the courtyard."""
import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());sea=next(a for a in actors if a.get_actor_label()=='CloudSea');assert sea.actor_has_tag('Memory')
def sig(a):
 r=a.get_actor_rotation()
 return [list(a.get_actor_location().to_tuple()),[r.pitch,r.yaw,r.roll],list(a.get_actor_scale3d().to_tuple()),a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)]]
before={a.get_name():sig(a) for a in actors if a!=sea};before_collision=str(sea.static_mesh_component.get_collision_enabled());before_pose=list(sea.get_actor_location().to_tuple())
base='/Game/Art/L2/MemoryLighting';path=base+'/M_CloudSeaTopOnly';tools=u.AssetToolsHelpers.get_asset_tools();m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset('M_CloudSeaTopOnly',base,u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m);m.set_editor_property('two_sided',False)
color=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);color.constant=u.LinearColor(.48,.55,.68,1);lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
fill=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);fill.constant=u.LinearColor(2160,2475,3060,1);lib.connect_material_property(fill,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
rough=lib.create_material_expression(m,u.MaterialExpressionConstant);rough.r=.98;lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m)
c=sea.static_mesh_component;c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,m);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');sea.set_actor_enable_collision(False)
assert str(c.get_collision_enabled())==before_collision and list(sea.get_actor_location().to_tuple())==before_pose
assert all(sig(a)==before[a.get_name()] for a in actors if a!=sea),'Other scene geometry or collision changed'
assert ls.save_current_level()
p=root/'SourceArt/L2/MemoryLighting/report.json';report=json.loads(p.read_text());report.pop('geometry_and_collision_unchanged',None);report.update(gameplay_geometry_and_collision_unchanged=True,cloud_sea_visual_mesh='one-sided horizontal plane',cloud_sea_cast_shadows=False,memory_courtyard_black_ceiling_removed=True);p.write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_MEMORY_CLOUD_SEA_ROOF_FIXED')
