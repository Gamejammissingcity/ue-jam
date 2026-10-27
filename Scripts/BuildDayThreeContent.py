"""Create new Blueprint-only prototypes using the optional JamAuthoring editor tool.

Run only in UE 5.7.4 with JamAuthoring enabled. Never overwrite existing assets.
"""
import json
from pathlib import Path
import unreal

if not unreal.SystemLibrary.get_engine_version().startswith('5.7.4-'):
    raise RuntimeError('Author prototype assets only with UE 5.7.4')

ROOT = '/Game/Jam/Prototype'
ACTOR = '/Script/Engine.Actor'
MATH = '/Script/Engine.KismetMathLibrary'
SYSTEM = '/Script/Engine.KismetSystemLibrary'
GAME = '/Script/Engine.GameplayStatics'
INTERFACE = ROOT + '/BPI_Interact.BPI_Interact_C'
PLAYER = ROOT + '/BP_CoreCharacter.BP_CoreCharacter_C'


def variable(name, typ='bool', default=None, cls=None):
    v = dict(name=name, type=typ)
    if default is not None:
        v['default'] = str(default)
    if cls:
        v['class'] = cls
    return v


def node(id, kind, member='', owner='', **defaults):
    return dict(id=id, kind=kind, member=member, owner=owner,
                defaults={k: str(v) for k, v in defaults.items()})


def call(id, member, owner='', **defaults):
    return node(id, 'call', member, owner, **defaults)


def get(id, member, owner=''):
    return node(id, 'get', member, owner)


def setv(id, member, owner='', **defaults):
    return node(id, 'set', member, owner, **defaults)


def link(a, ap, b, bp):
    return [a, ap, b, bp]


def flow(*ids):
    return [link(a, 'then', b, 'execute') for a, b in zip(ids, ids[1:])]


def graph(name, nodes, links):
    # Rows keep data and execution readable; explicit semantic layout can be refined later.
    for i, n in enumerate(nodes):
        n['x'] = (i % 5) * 340
        n['y'] = (i // 5) * 300
    return dict(name=name, nodes=nodes, links=links)


def build(name, parent=ACTOR, **kwargs):
    path = ROOT + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.log('Keeping existing prototype: ' + path)
        return unreal.load_asset(path)
    spec = dict(path=path, parent=parent, **kwargs)
    result = unreal.JamBlueprintAuthoring.apply_spec(json.dumps(spec))
    if not result.startswith('OK '):
        raise RuntimeError(result)
    return unreal.load_asset(path)


def query_graph():
    return graph('QueryInteraction', [get('enabled', 'Enabled'), get('prompt', 'Prompt')],
                 [link('entry', 'then', 'result', 'execute'),
                  link('enabled', 'Enabled', 'result', 'Available'),
                  link('prompt', 'Prompt', 'result', 'Prompt')])


def interact_vars(prompt):
    return [variable('Enabled', default='true'), variable('Prompt', 'string', prompt)]


def interaction_event():
    return node('interact', 'event', 'Interact', INTERFACE)


build('BPI_Interact', '/Script/CoreUObject.Interface', kind='interface', functions=[
    dict(name='QueryInteraction', inputs=[variable('Interactor', 'object', cls=ACTOR)],
         outputs=[variable('Available'), variable('Prompt', 'string')]),
    dict(name='Interact', inputs=[variable('Interactor', 'object', cls=ACTOR)]),
])

# State persists across map travel in the GameInstance, not in UI or level actors.
flags = ['EnteredMemory', 'GateOpened', 'BoatMoved', 'BridgePathOpen', 'ReachedFarBank',
         'L1Completed', 'L2Started', 'L2MirrorActive', 'L2ClueCollected', 'L2Returned',
         'DoctorTalkFinished', 'L2Completed', 'L3Started', 'L3Mirror1Active',
         'L3EnteredMemory', 'L3RouteFound', 'L3JumpCompleted', 'L3ReturnedToReality', 'L3Completed']
build('BP_QuestState', '/Script/Engine.GameInstance',
      variables=[variable('CurrentLevel', 'int', '1')] + [variable(f) for f in flags])

build('BP_NPCPrototype', variables=interact_vars('[E] Talk') + [variable('Dialogue', 'string', 'The old bridge is broken. Look for its reflection in the water.')],
      interfaces=[INTERFACE], components=[dict(name='Body', **{'class': '/Script/Engine.StaticMeshComponent'})],
      graphs=[query_graph(), graph('EventGraph', [interaction_event(), get('enabled', 'Enabled'),
          node('guard', 'branch'), get('dialogue', 'Dialogue'),
          call('say', 'PrintString', SYSTEM, Duration='5.0', bPrintToLog='true')],
          [link('interact', 'then', 'guard', 'execute'), link('enabled', 'Enabled', 'guard', 'Condition'),
           link('guard', 'then', 'say', 'execute'), link('dialogue', 'Dialogue', 'say', 'InString')])])

build('BP_WaterMirror', variables=interact_vars('[E] Enter water mirror') + [variable('Destination', 'object', cls=ACTOR), variable('LastTeleportSucceeded')],
      interfaces=[INTERFACE], components=[dict(name='Body', **{'class': '/Script/Engine.StaticMeshComponent'})],
      graphs=[query_graph(), graph('EventGraph', [interaction_event(), setv('reset', 'LastTeleportSucceeded', LastTeleportSucceeded='false'), get('enabled', 'Enabled'), node('guard', 'branch'),
          get('dest', 'Destination'), call('valid', 'IsValid', SYSTEM), node('validbranch', 'branch'),
          call('loc', 'K2_GetActorLocation', ACTOR), call('rot', 'K2_GetActorRotation', ACTOR),
          call('top', 'Add_VectorVector', MATH, B='(X=0,Y=0,Z=1)'),
          call('clearance', 'CapsuleTraceSingle', SYSTEM, Radius='42', HalfHeight='96', TraceChannel='TraceTypeQuery1', bTraceComplex='false', bIgnoreSelf='true'),
          call('clear', 'Not_PreBool', MATH), node('clearbranch', 'branch'),
          call('teleport', 'K2_TeleportTo', ACTOR), setv('result', 'LastTeleportSucceeded')],
          [link('interact', 'then', 'reset', 'execute'), link('reset', 'then', 'guard', 'execute'), link('enabled', 'Enabled', 'guard', 'Condition'),
           link('guard', 'then', 'validbranch', 'execute'), link('dest', 'Destination', 'valid', 'Object'),
           link('valid', 'ReturnValue', 'validbranch', 'Condition'), link('validbranch', 'then', 'clearance', 'execute'),
           link('loc', 'ReturnValue', 'clearance', 'Start'), link('loc', 'ReturnValue', 'top', 'A'),
           link('top', 'ReturnValue', 'clearance', 'End'), link('clearance', 'ReturnValue', 'clear', 'A'),
           link('clearance', 'then', 'clearbranch', 'execute'), link('clear', 'ReturnValue', 'clearbranch', 'Condition'),
           link('clearbranch', 'then', 'teleport', 'execute'),
           link('dest', 'Destination', 'loc', 'self'), link('dest', 'Destination', 'rot', 'self'),
           link('loc', 'ReturnValue', 'teleport', 'DestLocation'), link('rot', 'ReturnValue', 'teleport', 'DestRotation'),
           link('interact', 'Interactor', 'teleport', 'self'), link('teleport', 'then', 'result', 'execute'),
           link('teleport', 'ReturnValue', 'result', 'LastTeleportSucceeded')])])

MIRROR = ROOT + '/BP_WaterMirror.BP_WaterMirror_C'
build('BP_LeverPrototype', variables=interact_vars('[E] Activate mirror') + [variable('Mirror', 'object', cls=MIRROR), variable('ActivationCount', 'int', '0')],
      interfaces=[INTERFACE], components=[dict(name='Body', **{'class': '/Script/Engine.StaticMeshComponent'})],
      graphs=[query_graph(), graph('EventGraph', [interaction_event(), get('enabled', 'Enabled'), node('guard', 'branch'),
          get('mirror', 'Mirror'), call('valid', 'IsValid', SYSTEM), node('validbranch', 'branch'),
          setv('activate', 'Enabled', MIRROR, Enabled='true'), setv('disable', 'Enabled', Enabled='false'),
          setv('count', 'ActivationCount', ActivationCount='1'),
          call('message', 'PrintString', SYSTEM, InString='Mirror activated.', Duration='3.0')],
          [link('interact', 'then', 'guard', 'execute'), link('enabled', 'Enabled', 'guard', 'Condition'),
           link('guard', 'then', 'validbranch', 'execute'), link('mirror', 'Mirror', 'valid', 'Object'),
           link('valid', 'ReturnValue', 'validbranch', 'Condition'), link('validbranch', 'then', 'activate', 'execute'),
           link('mirror', 'Mirror', 'activate', 'self')] + flow('activate', 'disable', 'count', 'message'))])

template = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter.BP_ThirdPersonCharacter_C'
trace_nodes = [call('camera', 'GetPlayerCameraManager', GAME, PlayerIndex='0'),
               call('location', 'GetCameraLocation', '/Script/Engine.PlayerCameraManager'),
               call('rotation', 'GetCameraRotation', '/Script/Engine.PlayerCameraManager'),
               call('forward', 'GetForwardVector', MATH), call('scale', 'Multiply_VectorFloat', MATH, B='800.0'),
               call('end', 'Add_VectorVector', MATH),
               call('trace', 'LineTraceSingle', SYSTEM, TraceChannel='TraceTypeQuery1', bTraceComplex='false', bIgnoreSelf='true', DrawDebugType='None'),
               call('hit', 'BreakHitResult', GAME), setv('focus', 'FocusedActor'),
               node('query', 'message', 'QueryInteraction', INTERFACE), node('self', 'self'),
               call('origin', 'K2_GetActorLocation', ACTOR), call('distance', 'Vector_Distance', MATH),
               call('near', 'LessEqual_DoubleDouble', MATH, B='350.0'), call('allowed', 'BooleanAND', MATH),
               setv('available', 'CanInteract'), call('select', 'SelectString', MATH, B=''),
               setv('prompt', 'CurrentPrompt')]
trace_links = [link('entry', 'then', 'trace', 'execute'),
               link('camera', 'ReturnValue', 'location', 'self'), link('camera', 'ReturnValue', 'rotation', 'self'),
               link('rotation', 'ReturnValue', 'forward', 'InRot'), link('forward', 'ReturnValue', 'scale', 'A'),
               link('scale', 'ReturnValue', 'end', 'B'), link('location', 'ReturnValue', 'end', 'A'),
               link('location', 'ReturnValue', 'trace', 'Start'), link('end', 'ReturnValue', 'trace', 'End'),
               link('trace', 'OutHit', 'hit', 'Hit'), link('hit', 'HitActor', 'focus', 'FocusedActor'),
               link('trace', 'then', 'focus', 'execute'), link('focus', 'then', 'query', 'execute'),
               link('hit', 'HitActor', 'query', 'self'), link('self', 'self', 'query', 'Interactor'),
               link('hit', 'Location', 'distance', 'V1'), link('origin', 'ReturnValue', 'distance', 'V2'),
               link('distance', 'ReturnValue', 'near', 'A'), link('near', 'ReturnValue', 'allowed', 'A'),
               link('query', 'Available', 'allowed', 'B'),
               link('allowed', 'ReturnValue', 'available', 'CanInteract'), link('allowed', 'ReturnValue', 'select', 'bPickA'),
               link('query', 'Prompt', 'select', 'A'), link('select', 'ReturnValue', 'prompt', 'CurrentPrompt')] + flow('query', 'available', 'prompt')

build('BP_CoreCharacter', template,
      variables=[variable('FocusedActor', 'object', cls=ACTOR), variable('CanInteract'), variable('CurrentPrompt', 'string'), variable('ThirdPerson')],
      functions=[dict(name='UpdateFocus'), dict(name='TryInteract'), dict(name='SetThirdPerson', inputs=[variable('Active')])],
      graphs=[graph('UpdateFocus', trace_nodes, trace_links),
        graph('SetThirdPerson', [get('boom', 'CameraBoom'), call('eye', 'K2_SetRelativeLocation', '/Script/Engine.SceneComponent', NewLocation='(X=0,Y=0,Z=60)'),
             call('length', 'SelectFloat', MATH, A='400.0', B='0.0'),
             setv('arm', 'TargetArmLength', '/Script/Engine.SpringArmComponent'),
             get('mesh', 'Mesh'), call('not', 'Not_PreBool', MATH),
             call('hide', 'SetOwnerNoSee', '/Script/Engine.PrimitiveComponent'),
             setv('mode', 'ThirdPerson'), setv('yaw', 'bUseControllerRotationYaw'),
             get('move', 'CharacterMovement'),
             setv('orient', 'bOrientRotationToMovement', '/Script/Engine.CharacterMovementComponent')],
             [link('entry', 'then', 'eye', 'execute'), link('eye', 'then', 'arm', 'execute'), link('boom', 'CameraBoom', 'eye', 'self'), link('entry', 'Active', 'length', 'bPickA'),
              link('length', 'ReturnValue', 'arm', 'TargetArmLength'), link('boom', 'CameraBoom', 'arm', 'self'),
              link('entry', 'Active', 'not', 'A'), link('mesh', 'Mesh', 'hide', 'self'), link('not', 'ReturnValue', 'hide', 'bNewOwnerNoSee'),
              link('entry', 'Active', 'mode', 'ThirdPerson'), link('not', 'ReturnValue', 'yaw', 'bUseControllerRotationYaw'),
              link('move', 'CharacterMovement', 'orient', 'self'), link('entry', 'Active', 'orient', 'bOrientRotationToMovement')] + flow('arm', 'hide', 'mode', 'yaw', 'orient')),
        graph('TryInteract', [call('refresh', 'UpdateFocus'), get('can', 'CanInteract'), node('guard', 'branch'),
             get('focus', 'FocusedActor'), node('self', 'self'), node('interact', 'message', 'Interact', INTERFACE)],
             flow('entry', 'refresh', 'guard') + [link('can', 'CanInteract', 'guard', 'Condition'),
              link('guard', 'then', 'interact', 'execute'), link('focus', 'FocusedActor', 'interact', 'self'),
              link('self', 'self', 'interact', 'Interactor')]),
        graph('EventGraph', [node('begin', 'event', 'ReceiveBeginPlay', ACTOR), call('firstperson', 'SetThirdPerson', Active='false'),
             node('tick', 'event', 'ReceiveTick', ACTOR), call('update', 'UpdateFocus'),
             node('key', 'key', 'E'), call('try', 'TryInteract')],
             flow('begin', 'firstperson') + flow('tick', 'update') + [link('key', 'Pressed', 'try', 'execute')])])

build('BP_InteractionHUD', '/Script/Engine.HUD', graphs=[graph('EventGraph', [
    node('draw', 'event', 'ReceiveDrawHUD', '/Script/Engine.HUD'), call('pawn', 'GetPlayerPawn', GAME, PlayerIndex='0'),
    node('cast', 'cast', owner=PLAYER), get('prompt', 'CurrentPrompt', PLAYER),
    call('text', 'DrawText', '/Script/Engine.HUD', ScreenX='40', ScreenY='100', Scale='1.5', TextColor='(R=1,G=1,B=1,A=1)'),
    call('help', 'DrawText', '/Script/Engine.HUD', Text='WASD Move | Mouse Look | Space Jump | E Interact', ScreenX='40', ScreenY='40', Scale='1.1', TextColor='(R=1,G=1,B=1,A=1)'),
    call('cx', 'Multiply_DoubleDouble', MATH, B='0.5'), call('cy', 'Multiply_DoubleDouble', MATH, B='0.5'),
    call('cross', 'DrawText', '/Script/Engine.HUD', Text='+', TextColor='(R=1,G=1,B=1,A=1)')],
    [link('draw', 'SizeX', 'cx', 'A'), link('draw', 'SizeY', 'cy', 'A'), link('cx', 'ReturnValue', 'cross', 'ScreenX'), link('cy', 'ReturnValue', 'cross', 'ScreenY'), link('draw', 'then', 'cast', 'execute'), link('pawn', 'ReturnValue', 'cast', 'Object'),
     link('cast', 'AsBP Core Character', 'prompt', 'self'), link('prompt', 'CurrentPrompt', 'text', 'Text')] + flow('cast', 'text', 'help', 'cross'))])

build('BP_CameraModeTrigger', '/Script/Engine.TriggerBox', graphs=[graph('EventGraph', [
    node('enter', 'event', 'ReceiveActorBeginOverlap', ACTOR), node('leave', 'event', 'ReceiveActorEndOverlap', ACTOR),
    node('castin', 'cast', owner=PLAYER), node('castout', 'cast', owner=PLAYER),
    call('third', 'SetThirdPerson', PLAYER, Active='true'), call('first', 'SetThirdPerson', PLAYER, Active='false')],
    [link('enter', 'OtherActor', 'castin', 'Object'), link('leave', 'OtherActor', 'castout', 'Object'),
     link('castin', 'AsBP Core Character', 'third', 'self'), link('castout', 'AsBP Core Character', 'first', 'self')] +
    flow('enter', 'castin', 'third') + flow('leave', 'castout', 'first'))])

mode = build('BP_PrototypeGameMode', '/Script/Engine.GameModeBase')
defaults = unreal.get_default_object(mode.generated_class())
defaults.set_editor_property('default_pawn_class', unreal.load_class(None, PLAYER))
defaults.set_editor_property('player_controller_class', unreal.load_class(None, '/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController.BP_ThirdPersonPlayerController_C'))
defaults.set_editor_property('hud_class', unreal.load_class(None, ROOT + '/BP_InteractionHUD.BP_InteractionHUD_C'))
unreal.EditorAssetLibrary.save_loaded_asset(mode)
unreal.log('JAM_DAY3_BLUEPRINTS_OK')
