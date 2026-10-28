"""Read-only audit of authored L1 far-bank, return mirror and exit nodes."""
import unreal

assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
node_class = unreal.load_class(None, '/Script/WaterMirrorTown.WMNode')
node_type = type(unreal.get_default_object(node_class))
nodes = {}
for actor in actors:
    if isinstance(actor, node_type):
        key = str(actor.get_editor_property('id'))
        assert key not in nodes, 'Duplicate node Id: ' + key
        nodes[key] = actor

far_bank = nodes['FarBank']
assert far_bank.get_editor_property('kind') == unreal.WMKind.FAR_BANK
assert far_bank.get_editor_property('world_filter') == 1
assert str(far_bank.get_editor_property('requires_flag')) == 'bL1BridgePathOpen'
assert str(far_bank.get_editor_property('sets_flag')) == 'bL1ReachedFarBank'
assert str(nodes['M2'].get_editor_property('requires_flag')) == 'bL1ReachedFarBank'
assert nodes['M2'].get_editor_property('kind') == unreal.WMKind.MIRROR
exit_node = nodes['ExitL1']
assert exit_node.get_editor_property('kind') == unreal.WMKind.EXIT
for actor in [far_bank, nodes['M2'], exit_node]:
    assert actor.get_editor_property('bEnabled'), actor.get_name()
    extent = actor.get_editor_property('extent')
    assert min(extent.x, extent.y, extent.z) > 0
    unreal.log('L1 exit audit: ' + actor.get_name() + ' ' + str(actor.get_actor_location()))
director_type = type(unreal.get_default_object(unreal.load_class(None, '/Script/WaterMirrorTown.WMDirector')))
directors = [a for a in actors if isinstance(a, director_type)]
assert len(directors) == 1 and directors[0].get_editor_property('chapter') == 1
assert callable(getattr(directors[0], 'can_complete_level', None))
unreal.log('WM_L1_EXIT_CONFIGURATION_OK')
