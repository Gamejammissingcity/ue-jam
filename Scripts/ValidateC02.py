"""Read-only C02 asset compilation and existing L1 mechanism configuration audit."""
import unreal

for name, tag in [('BP_L1SluiceGate', 'Gate'), ('BP_L1WaterWheel', 'Wheel'), ('BP_L1Boat', 'Boat')]:
    bp = unreal.load_asset('/Game/WaterMirrorTown/Core/C02/' + name)
    assert bp, name
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    assert tag in [str(x) for x in cdo.get_editor_property('tags')], name
    component = cdo.get_component_by_class(unreal.StaticMeshComponent)
    assert component.get_editor_property('static_mesh'), name
    assert component.get_editor_property('mobility') == unreal.ComponentMobility.MOVABLE, name

editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert editor.load_level('/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
for tag in ['Boat', 'Gate', 'Wheel']:
    matches = [a for a in actors if tag in [str(t) for t in a.tags]]
    assert matches, tag
    for actor in matches:
        assert actor.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('mobility') == unreal.ComponentMobility.MOVABLE
        unreal.log('C02 existing L1 mechanism: ' + tag + ' ' + actor.get_name())
nodes = [a for a in actors if a.get_class().get_name() == 'WMNode' and str(a.get_editor_property('id')) == 'GateL1']
assert len(nodes) == 1
assert str(nodes[0].get_editor_property('sets_flag')) == 'bL1GateOpened'
assert nodes[0].get_editor_property('world_filter') == 0
unreal.log('WM_C02_ASSETS_AND_L1_OK')
