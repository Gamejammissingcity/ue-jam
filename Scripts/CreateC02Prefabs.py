"""Create missing C02 visual presets without modifying any map or existing asset."""
import unreal

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
folder = '/Game/WaterMirrorTown/Core/C02'
for name, tag, shape, scale, reality in [
    ('BP_L1SluiceGate', 'Gate', 'Cube', (2.5, .7, 2), True),
    ('BP_L1WaterWheel', 'Wheel', 'Cylinder', (2.5, .7, 2.5), True),
    ('BP_L1Boat', 'Boat', 'Cube', (3.6, 3.9, 3.4), False),
]:
    path = folder + '/' + name
    if assets.does_asset_exist(path):
        unreal.log('C02 keeping existing preset: ' + path)
        continue
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.StaticMeshActor)
    bp = tools.create_asset(name, folder, unreal.Blueprint, factory)
    assert bp, path
    cdo = unreal.get_default_object(bp.generated_class())
    component = cdo.get_component_by_class(unreal.StaticMeshComponent)
    assert component, path
    component.set_mobility(unreal.ComponentMobility.MOVABLE)
    component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/' + shape))
    component.set_editor_property('relative_scale3d', unreal.Vector(*scale))
    component.set_collision_profile_name('BlockAll')
    cdo.set_editor_property('tags', [unreal.Name(tag)] + ([unreal.Name('Reality')] if reality else []))
    assert assets.save_loaded_asset(bp), path
    unreal.log('C02 created preset: ' + path)
unreal.log('WM_C02_PREFABS_READY')
