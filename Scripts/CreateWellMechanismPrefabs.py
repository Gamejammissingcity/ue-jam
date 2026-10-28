"""Create missing well mechanism presets, compile them and audit L2 without saving maps."""
import unreal

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
folder = '/Game/WaterMirrorTown/Core/WellMechanism'
node_parent = unreal.load_class(None, '/Script/WaterMirrorTown.WMNode')
definitions = [
    ('BP_WellLever', node_parent, {'kind': unreal.WMKind.LEVER, 'id': unreal.Name('GateL2'),
     'display_name': '开启井边水闸', 'requires_flag': unreal.Name('bL2Started'), 'sets_flag': unreal.Name('bL2WaterRaised')}),
    ('BP_WellMirror', node_parent, {'kind': unreal.WMKind.MIRROR, 'id': unreal.Name('M3'),
     'display_name': '井边水镜', 'requires_flag': unreal.Name('bL2MirrorActive')}),
    ('BP_WellWater', unreal.StaticMeshActor, {}),
]
for name, parent, properties in definitions:
    path = folder + '/' + name
    bp = assets.load_asset(path) if assets.does_asset_exist(path) else None
    if not bp:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class', parent)
        bp = tools.create_asset(name, folder, unreal.Blueprint, factory)
        assert bp, path
        cdo = unreal.get_default_object(bp.generated_class())
        for key, value in properties.items():
            cdo.set_editor_property(key, value)
        if name == 'BP_WellWater':
            component = cdo.get_component_by_class(unreal.StaticMeshComponent)
            component.set_mobility(unreal.ComponentMobility.MOVABLE)
            component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cylinder'))
            component.set_editor_property('relative_scale3d', unreal.Vector(2.4, 2.4, .1))
            component.set_collision_profile_name('NoCollision')
            component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            cdo.set_editor_property('tags', [unreal.Name('WaterLevel'), unreal.Name('NoCollision')])
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        assert assets.save_loaded_asset(bp)
    else:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    for key, value in properties.items():
        assert cdo.get_editor_property(key) == value, path + ': existing settings differ; not overwritten'
    if name == 'BP_WellWater':
        component = cdo.get_component_by_class(unreal.StaticMeshComponent)
        assert component.get_editor_property('mobility') == unreal.ComponentMobility.MOVABLE
        assert component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
        assert {str(tag) for tag in cdo.tags} >= {'WaterLevel', 'NoCollision'}
    unreal.log('WELL_PREFAB_COMPILED ' + path)

assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
node_type = type(unreal.get_default_object(node_parent))
nodes = {str(a.get_editor_property('id')): a for a in actors if isinstance(a, node_type)}
assert nodes['GateL2'].get_editor_property('kind') == unreal.WMKind.LEVER
assert str(nodes['GateL2'].get_editor_property('sets_flag')) == 'bL2WaterRaised'
assert str(nodes['GateL2'].get_editor_property('requires_flag')) == 'bL2Started'
assert str(nodes['M3'].get_editor_property('requires_flag')) == 'bL2MirrorActive'
water = [a for a in actors if 'WaterLevel' in [str(t) for t in a.tags]]
assert water
for actor in water:
    assert actor.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('mobility') == unreal.ComponentMobility.MOVABLE
    assert not actor.get_actor_enable_collision()
unreal.log('WM_WELL_PREFABS_AND_L2_OK')
