"""Audit L2 evidence, doctor and exit without saving or changing the map."""
import unreal

assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
node_type = type(unreal.get_default_object(unreal.load_class(None, '/Script/WaterMirrorTown.WMNode')))
nodes = {}
for actor in actors:
    if isinstance(actor, node_type):
        node_id = str(actor.get_editor_property('id'))
        assert node_id not in nodes, 'Duplicate node Id: ' + node_id
        nodes[node_id] = actor
for name, kind in [('Doctor', unreal.WMKind.NPC), ('Clue', unreal.WMKind.CLUE), ('ReturnL2', unreal.WMKind.RETURN), ('ExitL2', unreal.WMKind.EXIT)]:
    actor = nodes[name]
    assert actor.get_editor_property('kind') == kind
    assert actor.get_editor_property('bEnabled')
    extent = actor.get_editor_property('extent')
    assert min(extent.x, extent.y, extent.z) > 0
    unreal.log('L2 completion node: ' + name + ' ' + str(actor.get_actor_location()))
assert nodes['Doctor'].get_editor_property('world_filter') == 0
assert nodes['Clue'].get_editor_property('world_filter') == 1
assert nodes['Clue'].get_editor_property('text').strip()
assert str(nodes['ReturnL2'].get_editor_property('requires_flag')) == 'bL2ClueCollected'
director_type = type(unreal.get_default_object(unreal.load_class(None, '/Script/WaterMirrorTown.WMDirector')))
directors = [a for a in actors if isinstance(a, director_type)]
assert len(directors) == 1 and directors[0].get_editor_property('chapter') == 2
assert callable(getattr(directors[0], 'close_dialogue', None))
assert callable(getattr(directors[0], 'can_complete_level', None))
unreal.log('WM_L2_COMPLETION_CONFIGURATION_OK')
