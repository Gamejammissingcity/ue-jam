"""C01/B03/B04：可供技美直接放置的机关、触发盒、水镜与镜头区域。"""
import sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts'))
from BlueprintSpec import *

QUEST = cls('BP_QuestManager')
BASE_PLAYER = LEGACY + '/BP_CoreCharacter.BP_CoreCharacter_C'
PLAYER = cls('BP_GameplayCharacter')
ARRAY = '/Script/Engine.KismetArrayLibrary'
BODY = [dict(name='Body', **{'class': '/Script/Engine.StaticMeshComponent'})]


def quest_nodes():
    return [call('instance', 'GetGameInstance', GAME), node('quest', 'cast', owner=QUEST)]


def quest_links():
    return [link('instance', 'ReturnValue', 'quest', 'Object')]


def qtarget(id):
    return link('quest', 'AsBP Quest Manager', id, 'self')


def guard_query(extra_nodes, extra_links, refs, start='quest'):
    ns = quest_nodes() + [get('enabled', 'Enabled'), get('prompt', 'Prompt')] + extra_nodes
    ls = quest_links() + [link('entry', 'then', 'quest', 'execute'), link('quest', 'CastFailed', 'result', 'execute'),
                         link('prompt', 'Prompt', 'result', 'Prompt')] + extra_links
    condition = conjunction(ns, ls, [('enabled', 'Enabled')] + refs, 'allowed')
    ls += [link(start, 'then', 'result', 'execute'), link(*condition, 'result', 'Available')]
    return graph('QueryInteraction', ns, ls)


# 相机区域使用集合语义：区域重叠、重复进入/退出以及区域销毁都不会提前切回。
camera_graphs = []
for name, operation in [('RegisterJumpZone', 'Array_AddUnique'), ('UnregisterJumpZone', 'Array_RemoveItem'), ('ClearJumpZones', 'Array_Clear')]:
    ns = [get('zones', 'ActiveJumpZones'), node('edit', 'array_call', operation, ARRAY), call('refresh', 'RefreshCamera')]
    ls = flow('entry', 'edit', 'refresh') + [link('zones', 'ActiveJumpZones', 'edit', 'TargetArray')]
    if name != 'ClearJumpZones':
        ls.append(link('entry', 'Zone', 'edit', 'NewItem' if operation=='Array_AddUnique' else 'Item'))
    camera_graphs.append(graph(name, ns, ls))
camera_graphs.append(graph('RefreshCamera', [get('zones', 'ActiveJumpZones'), node('length', 'array_call', 'Array_Length', ARRAY),
    call('active', 'Greater_IntInt', MATH, B=0), call('view', 'SetThirdPerson'),
    *quest_nodes(), call('state', 'SetJumpArea', QUEST)],
    flow('entry', 'view', 'quest', 'state') + quest_links() + [link('zones', 'ActiveJumpZones', 'length', 'TargetArray'),
    link('length', 'ReturnValue', 'active', 'A'), link('active', 'ReturnValue', 'view', 'Active'),
    link('active', 'ReturnValue', 'state', 'Active'), qtarget('state')]))
build('BP_GameplayCharacter', BASE_PLAYER, variables=[var('ActiveJumpZones', 'object', owner=ACTOR, array=True)],
      functions=[fn('RegisterJumpZone', [var('Zone', 'object', owner=ACTOR)]),
                 fn('UnregisterJumpZone', [var('Zone', 'object', owner=ACTOR)]), fn('ClearJumpZones'), fn('RefreshCamera')],
      graphs=camera_graphs)

ns = [node('self', 'self'), get('cached', 'CachedPlayer'), call('valid', 'IsValid', SYSTEM), node('guard', 'branch'),
      node('end', 'event', 'ReceiveEndPlay', ACTOR), call('cleanup', 'UnregisterJumpZone', PLAYER)]
ls = flow('end', 'guard', 'cleanup') + [link('cached', 'CachedPlayer', 'valid', 'Object'),
     link('valid', 'ReturnValue', 'guard', 'Condition'), link('cached', 'CachedPlayer', 'cleanup', 'self'), link('self', 'self', 'cleanup', 'Zone')]
for suffix, event, function in [('in', 'ReceiveActorBeginOverlap', 'RegisterJumpZone'), ('out', 'ReceiveActorEndOverlap', 'UnregisterJumpZone')]:
    ns += [node(suffix, 'event', event, ACTOR), node(suffix+'cast', 'cast', owner=PLAYER),
           put(suffix+'cache', 'CachedPlayer'), call(suffix+'call', function, PLAYER)]
    ls += flow(suffix, suffix+'cast', suffix+'cache', suffix+'call') + [link(suffix, 'OtherActor', suffix+'cast', 'Object'),
          link(suffix+'cast', 'AsBP Gameplay Character', suffix+'cache', 'CachedPlayer'),
          link(suffix+'cast', 'AsBP Gameplay Character', suffix+'call', 'self'), link('self', 'self', suffix+'call', 'Zone')]
build('BP_JumpArea', '/Script/Engine.TriggerBox', variables=[var('CachedPlayer', 'object', owner=PLAYER)], graphs=[graph('EventGraph', ns, ls)])

# 机关开始时锁住重复交互，技美可等 Timeline Finished 再调用 FinishActivation。
query = guard_query([get('pending', 'Pending'), call('idle', 'Not_PreBool', MATH), get('done', 'Done'),
    call('fresh', 'Not_PreBool', MATH), get('eventname', 'EventName'), call('can', 'CanApplyEvent', QUEST)],
    flow('quest', 'can') + [qtarget('can'), link('eventname', 'EventName', 'can', 'EventName'),
    link('pending', 'Pending', 'idle', 'A'), link('done', 'Done', 'fresh', 'A')],
    [('idle', 'ReturnValue'), ('fresh', 'ReturnValue'), ('can', 'Allowed')], 'can')
interact = graph('EventGraph', [node('interact', 'event', 'Interact', INTERFACE), call('query', 'QueryInteraction'),
    node('guard', 'branch'), put('pending', 'Pending', True), node('activated', 'broadcast', 'OnActivated'),
    get('wait', 'WaitForAnimation'), node('waitif', 'branch'), call('finish', 'FinishActivation')],
    flow('interact', 'query', 'guard', 'pending', 'activated', 'waitif') + [
    link('interact', 'Interactor', 'query', 'Interactor'), link('query', 'Available', 'guard', 'Condition'),
    link('wait', 'WaitForAnimation', 'waitif', 'Condition'), link('waitif', 'else', 'finish', 'execute')])
finish = graph('FinishActivation', [get('pending', 'Pending'), node('guard', 'branch'), *quest_nodes(),
    get('eventname', 'EventName'), call('apply', 'ApplyEvent', QUEST), put('clear', 'Pending', False),
    node('accepted', 'branch'), put('done', 'Done', True), node('completed', 'broadcast', 'OnCompleted')],
    flow('entry', 'guard', 'quest', 'apply', 'clear', 'accepted', 'done', 'completed') + quest_links() + [
    link('pending', 'Pending', 'guard', 'Condition'), qtarget('apply'), link('eventname', 'EventName', 'apply', 'EventName'),
    link('apply', 'Accepted', 'accepted', 'Condition'), link('eventname', 'EventName', 'completed', 'EventName')])
build('BP_QuestAction', variables=[var('Enabled', default=True), var('Prompt', 'string', '[E] Interact'),
      var('EventName', 'string', 'bGateOpened'), var('WaitForAnimation', default=False), var('Pending'), var('Done')],
      interfaces=[INTERFACE], components=BODY,
      functions=[fn('FinishActivation'), fn('CancelActivation')],
      dispatchers=[fn('OnActivated'), fn('OnCompleted', [var('EventName', 'string')])],
      graphs=[query, interact, finish, graph('CancelActivation', [put('clear', 'Pending', False)], flow('entry', 'clear'))])

# 区域事件和出口复用一个触发盒；只接受玩家，不接受物理道具或 NPC。
ns = [node('player', 'cast', owner=BASE_PLAYER), *quest_nodes(), get('expected', 'ExpectedLevel'), get('level', 'CurrentLevel', QUEST),
      call('same', 'EqualEqual_IntInt', MATH), node('guard', 'branch'), get('checkpoint', 'IsCheckpoint'), node('checkpointif', 'branch'),
      call('transform', 'GetTransform', ACTOR), call('record', 'RecordCheckpoint', QUEST), node('checkpointreturn', 'result'),
      get('exit', 'CompletesLevel'), node('exitif', 'branch'), call('complete', 'TryCompleteLevel', QUEST, AtRealityExit=True),
      node('exitreturn', 'result'), get('eventname', 'EventName'), call('apply', 'ApplyEvent', QUEST), node('eventreturn', 'result')]
ls = flow('entry', 'player', 'quest', 'guard', 'checkpointif', 'record', 'checkpointreturn') + quest_links() + [
     link('entry', 'Interactor', 'player', 'Object'), link('player', 'CastFailed', 'result', 'execute'),
     link('quest', 'CastFailed', 'result', 'execute'), qtarget('level'), link('level', 'CurrentLevel', 'same', 'A'),
     link('expected', 'ExpectedLevel', 'same', 'B'), link('same', 'ReturnValue', 'guard', 'Condition'), link('guard', 'else', 'result', 'execute'),
     link('checkpoint', 'IsCheckpoint', 'checkpointif', 'Condition'), qtarget('record'),
     link('entry', 'Interactor', 'transform', 'self'), link('transform', 'ReturnValue', 'record', 'Transform'),
     link('record', 'Accepted', 'checkpointreturn', 'Accepted'), link('checkpointif', 'else', 'exitif', 'execute'),
     link('exit', 'CompletesLevel', 'exitif', 'Condition'), qtarget('complete'), link('expected', 'ExpectedLevel', 'complete', 'LevelIndex'),
     link('complete', 'Completed', 'exitreturn', 'Accepted'), link('exitif', 'else', 'apply', 'execute'),
     qtarget('apply'), link('eventname', 'EventName', 'apply', 'EventName'), link('apply', 'Accepted', 'eventreturn', 'Accepted')]
ls += flow('exitif', 'complete', 'exitreturn') + flow('apply', 'eventreturn')
build('BP_QuestTrigger', '/Script/Engine.TriggerBox',
      variables=[var('ExpectedLevel', 'int', 1), var('EventName', 'string', 'bReachedFarBank'), var('CompletesLevel'), var('IsCheckpoint')],
      functions=[fn('TryTrigger', [var('Interactor', 'object', owner=ACTOR)], [var('Accepted')])],
      graphs=[graph('TryTrigger', ns, ls), graph('EventGraph', [node('overlap', 'event', 'ReceiveActorBeginOverlap', ACTOR), call('try', 'TryTrigger')],
              flow('overlap', 'try') + [link('overlap', 'OtherActor', 'try', 'Interactor')])])

# 水镜校验状态与实际胶囊尺寸，成功后才改任务状态，并同步玩家控制器朝向。
query = guard_query([get('dest', 'Destination'), call('valid', 'IsValid', SYSTEM), get('expected', 'ExpectedLevel'),
    get('level', 'CurrentLevel', QUEST), call('same', 'EqualEqual_IntInt', MATH),
    get('required', 'RequiredState'), call('empty', 'EqualEqual_StrStr', STRING, B=''), call('state', 'HasState', QUEST),
    call('unlocked', 'BooleanOR', MATH), get('to', 'ToMemory'), get('world', 'InMemory', QUEST), call('different', 'NotEqual_BoolBool', MATH)],
    flow('quest', 'state') + [link('dest', 'Destination', 'valid', 'Object'), qtarget('level'),
    link('level', 'CurrentLevel', 'same', 'A'), link('expected', 'ExpectedLevel', 'same', 'B'),
    link('required', 'RequiredState', 'empty', 'A'), link('required', 'RequiredState', 'state', 'StateName'), qtarget('state'),
    link('empty', 'ReturnValue', 'unlocked', 'A'), link('state', 'Value', 'unlocked', 'B'), qtarget('world'),
    link('world', 'InMemory', 'different', 'A'), link('to', 'ToMemory', 'different', 'B')],
    [('valid', 'ReturnValue'), ('same', 'ReturnValue'), ('unlocked', 'ReturnValue'), ('different', 'ReturnValue')], 'state')
ns = [node('interact', 'event', 'Interact', INTERFACE), put('reset', 'LastTeleportSucceeded', False),
      call('query', 'QueryInteraction'), node('guard', 'branch'), node('player', 'cast', owner=PLAYER), *quest_nodes(),
      get('dest', 'Destination'), call('loc', 'K2_GetActorLocation', ACTOR), call('rot', 'K2_GetActorRotation', ACTOR),
      get('capsule', 'CapsuleComponent', '/Script/Engine.Character'),
      call('radius', 'GetScaledCapsuleRadius', '/Script/Engine.CapsuleComponent'),
      call('height', 'GetScaledCapsuleHalfHeight', '/Script/Engine.CapsuleComponent'),
      call('top', 'Add_VectorVector', MATH, B='(X=0,Y=0,Z=1)'),
      call('trace', 'CapsuleTraceSingle', SYSTEM, TraceChannel='TraceTypeQuery1', bTraceComplex=False, bIgnoreSelf=True),
      call('clear', 'Not_PreBool', MATH), node('clearif', 'branch'), call('teleport', 'K2_TeleportTo', ACTOR),
      put('result', 'LastTeleportSucceeded'), node('success', 'branch'),
      get('movement', 'CharacterMovement', '/Script/Engine.Character'), call('stop', 'StopMovementImmediately', '/Script/Engine.MovementComponent'),
      call('camera', 'ClearJumpZones', PLAYER), get('to', 'ToMemory'), call('state', 'SetMemoryWorld', QUEST),
      call('controller', 'GetController', '/Script/Engine.Pawn'), call('validcontroller', 'IsValid', SYSTEM), node('controllerif', 'branch'),
      call('rotation', 'SetControlRotation', '/Script/Engine.Controller')]
ls = flow('interact', 'reset', 'query', 'guard', 'player', 'quest', 'trace', 'clearif', 'teleport', 'result', 'success', 'stop', 'camera', 'state', 'controllerif', 'rotation') + quest_links() + [
     link('interact', 'Interactor', 'query', 'Interactor'), link('query', 'Available', 'guard', 'Condition'),
     link('interact', 'Interactor', 'player', 'Object'), link('player', 'AsBP Gameplay Character', 'capsule', 'self'),
     link('capsule', 'CapsuleComponent', 'radius', 'self'), link('capsule', 'CapsuleComponent', 'height', 'self'),
     link('radius', 'ReturnValue', 'trace', 'Radius'), link('height', 'ReturnValue', 'trace', 'HalfHeight'),
     link('dest', 'Destination', 'loc', 'self'), link('dest', 'Destination', 'rot', 'self'),
     link('loc', 'ReturnValue', 'trace', 'Start'), link('loc', 'ReturnValue', 'top', 'A'), link('top', 'ReturnValue', 'trace', 'End'),
     link('trace', 'ReturnValue', 'clear', 'A'), link('clear', 'ReturnValue', 'clearif', 'Condition'),
     link('interact', 'Interactor', 'teleport', 'self'), link('loc', 'ReturnValue', 'teleport', 'DestLocation'),
     link('rot', 'ReturnValue', 'teleport', 'DestRotation'), link('teleport', 'ReturnValue', 'result', 'LastTeleportSucceeded'),
     link('teleport', 'ReturnValue', 'success', 'Condition'), link('player', 'AsBP Gameplay Character', 'movement', 'self'),
     link('movement', 'CharacterMovement', 'stop', 'self'), link('player', 'AsBP Gameplay Character', 'camera', 'self'),
     qtarget('state'), link('to', 'ToMemory', 'state', 'IsMemory'), link('player', 'AsBP Gameplay Character', 'controller', 'self'),
     link('controller', 'ReturnValue', 'validcontroller', 'Object'), link('validcontroller', 'ReturnValue', 'controllerif', 'Condition'),
     link('controller', 'ReturnValue', 'rotation', 'self'), link('rot', 'ReturnValue', 'rotation', 'NewRotation')]
build('BP_QuestMirror', variables=[var('Enabled', default=True), var('Prompt', 'string', '[E] Use mirror'),
      var('Destination', 'object', owner=ACTOR), var('LastTeleportSucceeded'), var('ToMemory', default=True),
      var('RequiredState', 'string', ''), var('ExpectedLevel', 'int', 1)], interfaces=[INTERFACE], components=BODY,
      graphs=[query, graph('EventGraph', ns, ls)])

# 联调示例船：用可见的移动模拟技美 Timeline，抵达后才提交完成事件。
ns = [node('tick', 'event', 'ReceiveTick', ACTOR), get('pending', 'Pending'), node('guard', 'branch'),
      call('loc', 'K2_GetActorLocation', ACTOR), get('target', 'MoveTarget'), call('targetloc', 'K2_GetActorLocation', ACTOR),
      call('valid', 'IsValid', SYSTEM), node('targetif', 'branch'),
      call('interpolate', 'VInterpTo_Constant', MATH, InterpSpeed=250), call('move', 'K2_SetActorLocation', ACTOR, bSweep=False),
      call('distance', 'Vector_Distance', MATH), call('near', 'LessEqual_DoubleDouble', MATH, B=5), node('arrived', 'branch'), call('finish', 'FinishActivation')]
ls = flow('tick', 'guard', 'targetif', 'move', 'arrived', 'finish') + [link('pending', 'Pending', 'guard', 'Condition'),
      link('target', 'MoveTarget', 'valid', 'Object'), link('valid', 'ReturnValue', 'targetif', 'Condition'),
      link('target', 'MoveTarget', 'targetloc', 'self'), link('loc', 'ReturnValue', 'interpolate', 'Current'),
      link('targetloc', 'ReturnValue', 'interpolate', 'Target'), link('tick', 'DeltaSeconds', 'interpolate', 'DeltaTime'),
      link('interpolate', 'ReturnValue', 'move', 'NewLocation'), link('loc', 'ReturnValue', 'distance', 'V1'),
      link('targetloc', 'ReturnValue', 'distance', 'V2'), link('distance', 'ReturnValue', 'near', 'A'), link('near', 'ReturnValue', 'arrived', 'Condition')]
build('BP_DemoBoat', cls('BP_QuestAction'), variables=[var('MoveTarget', 'object', owner=ACTOR)], graphs=[graph('EventGraph', ns, ls)])

# 技美事件订阅示例：小船完成 -> 开放通路；读档/重置也同步障碍物。
ns = [*quest_nodes(), node('self', 'self'), node('statehandler', 'delegate', 'HandleStateChanged'),
      node('levelhandler', 'delegate', 'HandleLevelCompleted'), node('bindstate', 'bind', 'OnStateChanged', QUEST),
      node('bindlevel', 'bind', 'OnLevelCompleted', QUEST), node('begin', 'event', 'ReceiveBeginPlay', ACTOR), call('sync', 'SyncBarrier')]
ls = flow('begin', 'quest', 'bindstate', 'bindlevel', 'sync') + quest_links() + [qtarget('bindstate'), qtarget('bindlevel'),
      link('self', 'self', 'statehandler', 'self'), link('self', 'self', 'levelhandler', 'self'),
      link('statehandler', 'OutputDelegate', 'bindstate', 'Delegate'), link('levelhandler', 'OutputDelegate', 'bindlevel', 'Delegate')]
ns2 = [get('count', 'EventCount'), call('add', 'Add_IntInt', MATH, B=1), put('countset', 'EventCount'),
       call('boat', 'EqualEqual_StrStr', STRING, B='bBoatMoved'), call('positive', 'BooleanAND', MATH), node('guard', 'branch'),
       *quest_nodes(), call('open', 'ApplyEvent', QUEST, EventName='bBridgePathOpen'), call('sync', 'SyncBarrier')]
ls2 = flow('entry', 'countset', 'guard', 'quest', 'open', 'sync') + quest_links() + [
      link('count', 'EventCount', 'add', 'A'), link('add', 'ReturnValue', 'countset', 'EventCount'),
      link('entry', 'StateName', 'boat', 'A'), link('boat', 'ReturnValue', 'positive', 'A'), link('entry', 'Value', 'positive', 'B'),
      link('positive', 'ReturnValue', 'guard', 'Condition'), link('guard', 'else', 'sync', 'execute'), qtarget('open')]
ns3 = [*quest_nodes(), get('barrier', 'Barrier'), call('valid', 'IsValid', SYSTEM), node('guard', 'branch'),
       call('state', 'HasState', QUEST, StateName='bBridgePathOpen'), call('closed', 'Not_PreBool', MATH),
       call('collision', 'SetActorEnableCollision', ACTOR), call('visible', 'SetActorHiddenInGame', ACTOR)]
ls3 = flow('entry', 'quest', 'guard', 'state', 'collision', 'visible') + quest_links() + [
      link('barrier', 'Barrier', 'valid', 'Object'), link('valid', 'ReturnValue', 'guard', 'Condition'), qtarget('state'),
      link('state', 'Value', 'closed', 'A'), link('closed', 'ReturnValue', 'collision', 'bNewActorEnableCollision'),
      link('state', 'Value', 'visible', 'bNewHidden'), link('barrier', 'Barrier', 'collision', 'self'), link('barrier', 'Barrier', 'visible', 'self')]
build('BP_DemoFlow', variables=[var('Barrier', 'object', owner=ACTOR), var('EventCount', 'int', 0), var('CompletedCount', 'int', 0)],
      functions=[fn('HandleStateChanged', [var('StateName', 'string'), var('Value'), var('Revision', 'int')]),
                 fn('HandleLevelCompleted', [var('CompletedLevel', 'int'), var('NextLevel', 'int')]), fn('SyncBarrier')],
      graphs=[graph('EventGraph', ns, ls), graph('HandleStateChanged', ns2, ls2), graph('SyncBarrier', ns3, ls3),
      graph('HandleLevelCompleted', [get('count', 'CompletedCount'), call('add', 'Add_IntInt', MATH, B=1), put('set', 'CompletedCount'),
          call('message', 'PrintString', SYSTEM, InString='Chapter complete. This is an integration test, not the final level.', Duration=8)],
          flow('entry', 'set', 'message') + [link('count', 'CompletedCount', 'add', 'A'), link('add', 'ReturnValue', 'set', 'CompletedCount')])])

mode_path = ROOT + '/BP_GameplayMode'
if not unreal.EditorAssetLibrary.does_asset_exist(mode_path):
    mode = build('BP_GameplayMode', LEGACY + '/BP_PrototypeGameMode.BP_PrototypeGameMode_C')
    unreal.get_default_object(mode.generated_class()).set_editor_property('default_pawn_class', unreal.load_class(None, PLAYER))
    unreal.EditorAssetLibrary.save_loaded_asset(mode)
unreal.log('JAM_GAMEPLAY_ACTORS_OK')
