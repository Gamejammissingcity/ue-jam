"""Build an isolated, self-terminating gameplay regression map (authoring tool required)."""
import unreal
exec(compile(open(unreal.Paths.project_dir() + 'Scripts/BuildDayThreeContent.py', encoding='utf-8').read(), 'BuildDayThreeContent.py', 'exec'))

ns = [node('begin', 'event', 'ReceiveBeginPlay', ACTOR), call('wait', 'Delay', SYSTEM, Duration='1.0'),
      call('pawn', 'GetPlayerPawn', GAME), node('cast', 'cast', owner=PLAYER),
      get('npc', 'NPC'), get('mirror', 'Mirror'), get('lever', 'Lever'), get('return', 'ReturnMirror'), get('blocked', 'BlockedTarget'),
      get('destination', 'Destination'), get('home', 'Home'),
      call('quit', 'QuitGame', SYSTEM), call('failed', 'QuitGame', SYSTEM)]
ls = flow('begin', 'wait', 'cast') + [link('pawn', 'ReturnValue', 'cast', 'Object')]
last = 'cast'

def step(n):
    global last
    ns.append(n)
    ls.append(link(last, 'then', n['id'], 'execute'))
    last = n['id']
    return last

def expect(label, source, pin):
    global last
    i = 'check' + str(len(ns))
    ns.extend([node(i, 'branch'), call(i+'pass', 'PrintString', SYSTEM, InString='JAM_PASS '+label, bPrintToLog='true'),
               call(i+'fail', 'PrintString', SYSTEM, InString='JAM_FAIL '+label, bPrintToLog='true')])
    ls.extend([link(last, 'then', i, 'execute'), link(source, pin, i, 'Condition'),
               link(i, 'then', i+'pass', 'execute'), link(i, 'else', i+'fail', 'execute'), link(i+'fail', 'then', 'failed', 'execute')])
    last = i+'pass'

def property_check(label, target, prop, owner, invert=False):
    i = 'prop' + str(len(ns))
    ns.append(get(i, prop, owner)); ls.append(link(target, {'mirror':'Mirror','lever':'Lever','return':'ReturnMirror'}[target], i, 'self'))
    if invert:
        ns.append(call(i+'not', 'Not_PreBool', MATH)); ls.append(link(i, prop, i+'not', 'A')); expect(label, i+'not', 'ReturnValue')
    else:
        expect(label, i, prop)

def interact(target, prop):
    i = step(node('interact'+str(len(ns)), 'message', 'Interact', INTERFACE))
    ls.extend([link(target, prop, i, 'self'), link('pawn', 'ReturnValue', i, 'Interactor')])

def position_check(label, target, prop):
    i = 'pos' + str(len(ns))
    ns.extend([call(i, 'K2_GetActorLocation', ACTOR), call(i+'target', 'K2_GetActorLocation', ACTOR),
               call(i+'distance', 'Vector_Distance', MATH), call(i+'near', 'LessEqual_DoubleDouble', MATH, B='15')])
    ls.extend([link('pawn', 'ReturnValue', i, 'self'), link(target, prop, i+'target', 'self'),
               link(i, 'ReturnValue', i+'distance', 'V1'), link(i+'target', 'ReturnValue', i+'distance', 'V2'),
               link(i+'distance', 'ReturnValue', i+'near', 'A')])
    expect(label, i+'near', 'ReturnValue')

def aim_and_use(target, prop, label):
    i = 'aim' + str(len(ns))
    ns.extend([call(i+'pc', 'GetPlayerController', GAME), call(i+'cam', 'GetPlayerCameraManager', GAME),
               call(i+'eye', 'GetCameraLocation', '/Script/Engine.PlayerCameraManager'), call(i+'loc', 'K2_GetActorLocation', ACTOR),
               call(i+'rot', 'FindLookAtRotation', MATH)])
    ls.extend([link(i+'cam', 'ReturnValue', i+'eye', 'self'), link(target, prop, i+'loc', 'self'),
               link(i+'eye', 'ReturnValue', i+'rot', 'Start'), link(i+'loc', 'ReturnValue', i+'rot', 'Target')])
    step(call(i+'look', 'SetControlRotation', '/Script/Engine.Controller'))
    ls.extend([link(i+'pc', 'ReturnValue', i+'look', 'self'), link(i+'rot', 'ReturnValue', i+'look', 'NewRotation')])
    step(call(i+'wait', 'Delay', SYSTEM, Duration='0.2'))
    step(call(i+'refresh', 'UpdateFocus', PLAYER)); ls.append(link('cast', 'AsBP Core Character', i+'refresh', 'self'))
    ns.extend([get(i+'can', 'CanInteract', PLAYER), get(i+'focus', 'FocusedActor', PLAYER), call(i+'equal', 'EqualEqual_ObjectObject', MATH)])
    ls.extend([link('cast', 'AsBP Core Character', i+'can', 'self'), link('cast', 'AsBP Core Character', i+'focus', 'self'),
               link(i+'focus', 'FocusedActor', i+'equal', 'A'), link(target, prop, i+'equal', 'B')])
    expect(label+' offers interaction', i+'can', 'CanInteract')
    expect(label+' ray hits correct actor', i+'equal', 'ReturnValue')
    step(call(i+'use', 'TryInteract', PLAYER)); ls.append(link('cast', 'AsBP Core Character', i+'use', 'self'))

interact('mirror', 'Mirror')
property_check('disabled mirror', 'mirror', 'LastTeleportSucceeded', MIRROR, True)
position_check('disabled mirror preserves position', 'home', 'Home')
aim_and_use('npc', 'NPC', 'NPC')
aim_and_use('lever', 'Lever', 'lever')
property_check('lever enables mirror', 'mirror', 'Enabled', MIRROR)
property_check('lever is single use', 'lever', 'Enabled', ROOT+'/BP_LeverPrototype.BP_LeverPrototype_C', True)
interact('lever', 'Lever')
interact('mirror', 'Mirror')
property_check('clear destination accepted', 'mirror', 'LastTeleportSucceeded', MIRROR)
position_check('forward teleport', 'destination', 'Destination')
interact('return', 'ReturnMirror')
property_check('return mirror accepted', 'return', 'LastTeleportSucceeded', MIRROR)
position_check('return teleport', 'home', 'Home')
i = step(setv('blockdestination', 'Destination', MIRROR))
ls.extend([link('mirror', 'Mirror', i, 'self'), link('blocked', 'BlockedTarget', i, 'Destination')])
interact('mirror', 'Mirror')
property_check('blocked destination rejected', 'mirror', 'LastTeleportSucceeded', MIRROR, True)
position_check('blocked destination preserves position', 'home', 'Home')
for value in [True, False]:
    i = step(call('camera'+str(value), 'SetThirdPerson', PLAYER, Active=str(value).lower()))
    ls.append(link('cast', 'AsBP Core Character', i, 'self'))
    ns.append(get(i+'state', 'ThirdPerson', PLAYER)); ls.append(link('cast', 'AsBP Core Character', i+'state', 'self'))
    if value: expect('third person enabled', i+'state', 'ThirdPerson')
    else:
        ns.append(call(i+'not', 'Not_PreBool', MATH)); ls.append(link(i+'state', 'ThirdPerson', i+'not', 'A'))
        expect('first person restored', i+'not', 'ReturnValue')
for label, location, third_person in [('zone enter', '(X=1100,Y=-700,Z=120)', True), ('zone leave', '(X=0,Y=0,Z=100)', False)]:
    i = 'zone'+str(third_person)
    step(call(i, 'K2_SetActorLocation', ACTOR, NewLocation=location, bSweep='false', bTeleport='true'))
    ls.append(link('pawn', 'ReturnValue', i, 'self'))
    step(call(i+'wait', 'Delay', SYSTEM, Duration='0.2'))
    ns.append(get(i+'state', 'ThirdPerson', PLAYER)); ls.append(link('cast', 'AsBP Core Character', i+'state', 'self'))
    if third_person: expect(label, i+'state', 'ThirdPerson')
    else:
        ns.append(call(i+'not', 'Not_PreBool', MATH)); ls.append(link(i+'state', 'ThirdPerson', i+'not', 'A'))
        expect(label, i+'not', 'ReturnValue')
step(call('jump', 'Jump', '/Script/Engine.Character')); ls.append(link('cast', 'AsBP Core Character', 'jump', 'self'))
step(call('jumpwait', 'Delay', SYSTEM, Duration='0.15'))
ns.extend([call('velocity', 'GetVelocity', ACTOR), call('splitvelocity', 'BreakVector', MATH), call('rising', 'Greater_DoubleDouble', MATH, B='10')])
ls.extend([link('pawn', 'ReturnValue', 'velocity', 'self'), link('velocity', 'ReturnValue', 'splitvelocity', 'InVec'), link('splitvelocity', 'Z', 'rising', 'A')])
expect('template jump rises', 'rising', 'ReturnValue')
step(call('passed', 'PrintString', SYSTEM, InString='JAM_RUNTIME_TESTS_OK', bPrintToLog='true'))
ls.append(link(last, 'then', 'quit', 'execute'))
build('BP_RuntimeSmokeTest', variables=[variable(n,'object',cls=c) for n,c in [
    ('NPC',ACTOR), ('Mirror',MIRROR), ('ReturnMirror',MIRROR), ('Lever',ROOT+'/BP_LeverPrototype.BP_LeverPrototype_C'),
    ('BlockedTarget',ACTOR), ('Destination',ACTOR), ('Home',ACTOR)]], graphs=[graph('EventGraph', ns, ls)])

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
test_map = ROOT + '/L_RuntimeSmokeTest'
if not unreal.EditorAssetLibrary.does_asset_exist(test_map):
    assert levels.load_level(ROOT+'/L_CorePlayground')
    objects = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    blocker = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(3000,0,100))
    blocker.set_actor_label('BlockedDestinationFixture')
    blocker.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube.Cube'))
    blocker.static_mesh_component.set_collision_profile_name('BlockAll')
    blocker.set_actor_scale3d(unreal.Vector(20,20,20))
    driver = actors.spawn_actor_from_class(unreal.load_class(None, ROOT+'/BP_RuntimeSmokeTest.BP_RuntimeSmokeTest_C'), unreal.Vector(0,0,300))
    for prop,label in [('NPC','NPC_OfflineDialogue'),('Mirror','Mirror_A_LockedUntilLever'),('ReturnMirror','Mirror_B_Return'),('Lever','Lever_EnablesMirrorA'),
                       ('Destination','Mirror_A_SafeDestination'),('Home','Mirror_B_SafeDestination')]:
        driver.set_editor_property(prop, objects[label])
    driver.set_editor_property('BlockedTarget', blocker)
    assert unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), test_map)
unreal.log('JAM_RUNTIME_FIXTURE_OK')
