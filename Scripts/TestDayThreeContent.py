"""Exercise the saved prototype Blueprints in an isolated editor test world.

Does not save the map or assets. Runtime input/visual checks remain separate.
"""
import json
from pathlib import Path
import unreal

ROOT = '/Game/Jam/Prototype'
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
assert levels.load_level(ROOT + '/L_CorePlayground')
results = []


def near(a, b, tolerance=1.0):
    return ((a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2) <= tolerance*tolerance


def check(name, condition):
    results.append(dict(test=name, passed=bool(condition)))
    if not condition:
        raise AssertionError(name)


for name in ['BPI_Interact', 'BP_CoreCharacter', 'BP_NPCPrototype', 'BP_LeverPrototype',
             'BP_WaterMirror', 'BP_CameraModeTrigger', 'BP_InteractionHUD', 'BP_QuestState', 'BP_PrototypeGameMode']:
    bp = assets.load_asset(ROOT + '/' + name)
    check('reload ' + name, bool(bp and bp.generated_class()))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)

objects = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
player = actors.spawn_actor_from_class(unreal.load_class(None, ROOT + '/BP_CoreCharacter.BP_CoreCharacter_C'), unreal.Vector(0, 0, 100))
mirror = objects['Mirror_A_LockedUntilLever']
lever = objects['Lever_EnablesMirrorA']
npc = objects['NPC_OfflineDialogue']

try:
    start = player.get_actor_location()
    mirror.call_method('Interact', args=(player,))
    check('disabled mirror does not move player', near(player.get_actor_location(), start))
    lever.call_method('Interact', args=(player,))
    check('lever enables mirror', mirror.get_editor_property('Enabled'))
    check('lever disables repeated interaction', not lever.get_editor_property('Enabled'))
    lever.call_method('Interact', args=(player,))
    check('lever activates once', lever.get_editor_property('ActivationCount') == 1)
    npc.call_method('Interact', args=(player,))
    check('NPC remains repeatable', npc.get_editor_property('Enabled'))
    mirror.call_method('Interact', args=(player,))
    check('enabled mirror reports success', mirror.get_editor_property('LastTeleportSucceeded'))
    check('mirror reaches target', near(player.get_actor_location(), objects['Mirror_A_SafeDestination'].get_actor_location(), 10))
    objects['Mirror_B_Return'].call_method('Interact', args=(player,))
    check('second instance returns player', near(player.get_actor_location(), start, 10))
    destination = mirror.get_editor_property('Destination')
    mirror.set_editor_property('Destination', None)
    mirror.call_method('Interact', args=(player,))
    check('missing destination leaves player safe', near(player.get_actor_location(), start))
    check('failed request clears previous success', not mirror.get_editor_property('LastTeleportSucceeded'))
    mirror.set_editor_property('Destination', destination)
    # Collision assertions run in L_RuntimeSmokeTest with an active physics world.
    player.call_method('SetThirdPerson', args=(True,))
    check('third person state', player.get_editor_property('ThirdPerson'))
    player.call_method('SetThirdPerson', args=(False,))
    check('first person state restored', not player.get_editor_property('ThirdPerson'))
finally:
    actors.destroy_actor(player)
    Path(unreal.Paths.project_dir(), 'Artifacts', 'day3-tests.json').write_text(json.dumps(results, indent=2), encoding='utf-8')

unreal.log('JAM_DAY3_TESTS_OK')
