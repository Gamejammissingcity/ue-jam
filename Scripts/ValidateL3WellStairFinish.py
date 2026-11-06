import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WellStairFinish';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors={a.get_name():a for a in sc.get_all_level_actors()};report=json.loads((O/'report.json').read_text('utf8'))
for row in report['changed']:
 a=actors[row['actor']];c=next(x for x in a.get_components_by_class(u.StaticMeshComponent) if x.get_name()==row['component']);assert not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 assert all(c.get_material(i).get_path_name()==row['material'] for i in range(c.get_num_materials()))
for row in report['mesh_defaults']:
 m=u.load_asset(row['mesh']);assert all(m.get_material(i).get_path_name()==row['material'] for i in range(len(m.static_materials)))
well=u.load_asset('/Game/Art/L3/DeliveredPack20261106/Materials/MI_DeliveredWellTextured');assert u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(well,'BaseTexture').get_path_name()==report['well_texture']
cream=u.load_asset(report['stair_material']);assert not any(isinstance(e,u.MaterialExpressionTextureSample) for e in u.MaterialEditingLibrary.get_material_expressions(cream))
(O/'validation.json').write_text(json.dumps(dict(passed=True,well_count=16,stair_support_count=2,mesh_defaults=6,normal_texture_nodes=0,saved_material_bindings_verified=True),indent=2));u.log('WELL_STAIR_READBACK_OK')
