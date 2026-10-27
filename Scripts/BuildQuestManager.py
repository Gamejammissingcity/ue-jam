"""B05：按飞书 S00–S21 创建集中任务状态、条件检查、事件与存档。

运行方式见 Docs/前三天接口与验收.md。只创建 Gameplay 下的新资产。
"""
import sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts'))
from BlueprintSpec import *

# (状态名，所属章节，先决条件，世界要求)。None 表示不限现实/记忆。
RULES = [
    ('bEnteredMemory', 1, [], True),
    ('bGateOpened', 1, ['bEnteredMemory'], True),
    ('bBoatMoved', 1, ['bGateOpened'], True),
    ('bBridgePathOpen', 1, ['bBoatMoved'], True),
    ('bReachedFarBank', 1, ['bBridgePathOpen'], True),
    ('bL2Started', 2, [], False),
    ('bL2MirrorActive', 2, ['bL2Started'], False),
    ('bL2CheckpointReached', 2, ['bL2MirrorActive'], True),
    ('bL2ClueCollected', 2, ['bL2MirrorActive'], True),
    ('bL2Returned', 2, ['bL2Started', 'bL2ClueCollected'], False),
    ('bDoctorTalkFinished', 2, ['bL2ClueCollected', 'bL2Returned'], False),
    ('bL3Started', 3, [], False),
    ('bL3Mirror1Active', 3, ['bL3Started'], False),
    ('bL3EnteredMemory', 3, ['bL3Mirror1Active'], True),
    ('bL3RouteFound', 3, ['bL3EnteredMemory'], True),
    ('bL3CheckpointReached', 3, ['bL3RouteFound'], True),
    ('bL3JumpCompleted', 3, ['bL3RouteFound'], True),
    ('bL3ReturnedToReality', 3, ['bL3JumpCompleted'], False),
]
FLAGS = [r[0] for r in RULES] + ['bL1Completed', 'bL2InJumpArea', 'bL2Completed', 'bL3Completed']
COMPLETION = {1: ['bBridgePathOpen', 'bReachedFarBank'],
              2: ['bL2ClueCollected', 'bL2Returned', 'bDoctorTalkFinished'],
              3: ['bL3JumpCompleted', 'bL3ReturnedToReality']}
SAVE = cls('BP_QuestSave')
DATA = [var(f, default=False) for f in FLAGS] + [var('CurrentLevel', 'int', 1), var('InMemory', default=False),
    var('CheckpointTransform', 'struct', struct='/Script/CoreUObject.Transform'),
    var('CheckpointLevel', 'int', 0), var('HasCheckpoint', default=False)]
build('BP_QuestSave', '/Script/Engine.SaveGame', variables=DATA + [var('SchemaVersion', 'int', 1)])

functions = [fn('HasState', [var('StateName', 'string')], [var('Value')]),
    fn('CanApplyEvent', [var('EventName', 'string')], [var('Allowed')]),
    fn('ApplyEvent', [var('EventName', 'string')], [var('Accepted')]),
    fn('NotifyChanged', [var('StateName', 'string'), var('Value')]),
    fn('TryCompleteLevel', [var('LevelIndex', 'int'), var('AtRealityExit')], [var('Completed')]),
    fn('SetMemoryWorld', [var('IsMemory')]), fn('SetJumpArea', [var('Active')]),
    fn('RecordCheckpoint', [var('Transform', 'struct', struct='/Script/CoreUObject.Transform')], [var('Accepted')]),
    fn('SaveProgress', outputs=[var('Succeeded')]), fn('LoadProgress', outputs=[var('Succeeded')]),
    fn('ResetProgress'), fn('GetObjectiveText', outputs=[var('Text', 'string')])]
graphs = []

# 未知名称一律 false；返回节点不使用共享临时变量。
ns, ls, previous = [], [], ('entry', 'then')
for i, flag in enumerate(FLAGS):
    key = 'state' + str(i)
    ns += [call(key, 'EqualEqual_StrStr', STRING, B=flag), node(key+'if', 'branch'),
           get(key+'value', flag), node(key+'return', 'result')]
    ls += [link(*previous, key+'if', 'execute'), link('entry', 'StateName', key, 'A'),
           link(key, 'ReturnValue', key+'if', 'Condition'), link(key+'if', 'then', key+'return', 'execute'),
           link(key+'value', flag, key+'return', 'Value')]
    previous = key+'if', 'else'
ls.append(link(*previous, 'result', 'execute'))
graphs.append(graph('HasState', ns, ls))

# 状态推进必须满足章节、前置事件和世界条件；已处理的事件不能再次奖励。
ns, ls, previous = [get('level', 'CurrentLevel'), get('memory', 'InMemory'),
    call('reality', 'Not_PreBool', MATH), get('gameover', 'bL3Completed'), call('running', 'Not_PreBool', MATH)], [], ('entry', 'then')
ls += [link('memory', 'InMemory', 'reality', 'A'), link('gameover', 'bL3Completed', 'running', 'A')]
for i, (flag, level, deps, world) in enumerate(RULES):
    p = 'rule' + str(i)
    ns += [call(p, 'EqualEqual_StrStr', STRING, B=flag), node(p+'if', 'branch'),
           get(p+'done', flag), call(p+'fresh', 'Not_PreBool', MATH),
           call(p+'level', 'EqualEqual_IntInt', MATH, B=level), node(p+'return', 'result')]
    ls += [link(*previous, p+'if', 'execute'), link('entry', 'EventName', p, 'A'),
           link(p, 'ReturnValue', p+'if', 'Condition'), link(p+'if', 'then', p+'return', 'execute'),
           link(p+'done', flag, p+'fresh', 'A'), link('level', 'CurrentLevel', p+'level', 'A')]
    refs = [(p+'fresh', 'ReturnValue'), (p+'level', 'ReturnValue'), ('running', 'ReturnValue')]
    if world is not None:
        refs.append(('memory', 'InMemory') if world else ('reality', 'ReturnValue'))
    for j, dep in enumerate(deps):
        ns.append(get(p+'dep'+str(j), dep)); refs.append((p+'dep'+str(j), dep))
    condition = conjunction(ns, ls, refs, p+'and')
    ls.append(link(*condition, p+'return', 'Allowed'))
    previous = p+'if', 'else'
ls.append(link(*previous, 'result', 'execute'))
graphs.append(graph('CanApplyEvent', ns, ls))

ns = [call('can', 'CanApplyEvent'), node('guard', 'branch'), node('ok', 'result', Accepted=True)]
ls = flow('entry', 'can', 'guard') + [link('entry', 'EventName', 'can', 'EventName'),
     link('can', 'Allowed', 'guard', 'Condition'), link('guard', 'else', 'result', 'execute')]
previous = 'guard', 'then'
for i, (flag, _, _, _) in enumerate(RULES):
    p = 'apply'+str(i)
    ns += [call(p, 'EqualEqual_StrStr', STRING, B=flag), node(p+'if', 'branch'),
           put(p+'set', flag, True), call(p+'notify', 'NotifyChanged', StateName=flag, Value=True)]
    ls += [link(*previous, p+'if', 'execute'), link('entry', 'EventName', p, 'A'),
           link(p, 'ReturnValue', p+'if', 'Condition')] + flow(p+'if', p+'set', p+'notify', 'ok')
    previous = p+'if', 'else'
ls.append(link(*previous, 'result', 'execute'))
graphs.append(graph('ApplyEvent', ns, ls))
graphs.append(graph('NotifyChanged', [get('revision', 'Revision'), call('add', 'Add_IntInt', MATH, B=1),
    put('set', 'Revision'), node('notify', 'broadcast', 'OnStateChanged')],
    flow('entry', 'set', 'notify') + [link('revision', 'Revision', 'add', 'A'), link('add', 'ReturnValue', 'set', 'Revision'),
    link('entry', 'StateName', 'notify', 'StateName'), link('entry', 'Value', 'notify', 'Value'),
    link('revision', 'Revision', 'notify', 'Revision')]))

ns = [get('level', 'CurrentLevel'), get('memory', 'InMemory'), call('real', 'Not_PreBool', MATH),
      call('match', 'EqualEqual_IntInt', MATH), node('guard', 'branch'), node('ok', 'result', Completed=True)]
ls = [link('memory', 'InMemory', 'real', 'A'), link('level', 'CurrentLevel', 'match', 'A'),
      link('entry', 'LevelIndex', 'match', 'B'), link('entry', 'then', 'guard', 'execute'), link('guard', 'else', 'result', 'execute')]
condition = conjunction(ns, ls, [('entry', 'AtRealityExit'), ('real', 'ReturnValue'), ('match', 'ReturnValue')], 'initial')
ls.append(link(*condition, 'guard', 'Condition')); previous = 'guard', 'then'
for level, deps in COMPLETION.items():
    p = 'chapter'+str(level); flag = 'bL'+str(level)+'Completed'
    ns += [call(p, 'EqualEqual_IntInt', MATH, B=level), node(p+'if', 'branch'), get(p+'done', flag),
           call(p+'fresh', 'Not_PreBool', MATH), node(p+'ready', 'branch'), put(p+'set', flag, True),
           put(p+'advance', 'CurrentLevel', min(level+1, 3)), call(p+'notify', 'NotifyChanged', StateName=flag, Value=True),
           call(p+'save', 'SaveProgress'), node(p+'broadcast', 'broadcast', 'OnLevelCompleted', CompletedLevel=level, NextLevel=level+1 if level<3 else 0)]
    ls += [link(*previous, p+'if', 'execute'), link('entry', 'LevelIndex', p, 'A'), link(p, 'ReturnValue', p+'if', 'Condition'),
           link(p+'done', flag, p+'fresh', 'A'), link(p+'ready', 'else', 'result', 'execute')]
    refs = [(p+'fresh', 'ReturnValue')]
    for j, dep in enumerate(deps):
        ns.append(get(p+'dep'+str(j), dep)); refs.append((p+'dep'+str(j), dep))
    condition = conjunction(ns, ls, refs, p+'and'); ls.append(link(*condition, p+'ready', 'Condition'))
    ls += flow(p+'if', p+'ready', p+'set', p+'advance', p+'notify', p+'save', p+'broadcast', 'ok')
    previous = p+'if', 'else'
ls.append(link(*previous, 'result', 'execute')); graphs.append(graph('TryCompleteLevel', ns, ls))

# 水镜只有在实际传送成功后调用此函数；世界变化和任务事件分开表达。
ns = [get('previousworld', 'InMemory'), call('changed', 'NotEqual_BoolBool', MATH), node('changedif', 'branch'),
      put('world', 'InMemory'), node('direction', 'branch'), get('level', 'CurrentLevel'),
      call('is1', 'EqualEqual_IntInt', MATH, B=1), node('enter1', 'branch'),
      call('l1', 'ApplyEvent', EventName='bEnteredMemory'), call('l3', 'ApplyEvent', EventName='bL3EnteredMemory'),
      call('is2', 'EqualEqual_IntInt', MATH, B=2), node('leave2', 'branch'),
      call('l2return', 'ApplyEvent', EventName='bL2Returned'), call('l3return', 'ApplyEvent', EventName='bL3ReturnedToReality'),
      call('notify', 'NotifyChanged', StateName='InMemory')]
ls = flow('entry', 'changedif', 'world', 'notify', 'direction') + [
      link('previousworld', 'InMemory', 'changed', 'A'), link('entry', 'IsMemory', 'changed', 'B'),
      link('changed', 'ReturnValue', 'changedif', 'Condition'), link('entry', 'IsMemory', 'world', 'InMemory'),
      link('entry', 'IsMemory', 'notify', 'Value'), link('entry', 'IsMemory', 'direction', 'Condition'),
      link('level', 'CurrentLevel', 'is1', 'A'), link('level', 'CurrentLevel', 'is2', 'A'),
      link('is1', 'ReturnValue', 'enter1', 'Condition'), link('is2', 'ReturnValue', 'leave2', 'Condition'),
      link('direction', 'then', 'enter1', 'execute'), link('direction', 'else', 'leave2', 'execute'),
      link('enter1', 'then', 'l1', 'execute'), link('enter1', 'else', 'l3', 'execute'),
      link('leave2', 'then', 'l2return', 'execute'), link('leave2', 'else', 'l3return', 'execute')]
graphs.append(graph('SetMemoryWorld', ns, ls))
graphs.append(graph('SetJumpArea', [get('level', 'CurrentLevel'), call('l2', 'EqualEqual_IntInt', MATH, B=2),
    call('active', 'BooleanAND', MATH), get('previous', 'bL2InJumpArea'), call('changed', 'NotEqual_BoolBool', MATH),
    node('changedif', 'branch'), put('set', 'bL2InJumpArea'), call('notify', 'NotifyChanged', StateName='bL2InJumpArea')],
    flow('entry', 'changedif', 'set', 'notify') +
    [link('level', 'CurrentLevel', 'l2', 'A'), link('entry', 'Active', 'active', 'A'),
     link('l2', 'ReturnValue', 'active', 'B'), link('active', 'ReturnValue', 'set', 'bL2InJumpArea'),
     link('previous', 'bL2InJumpArea', 'changed', 'A'), link('active', 'ReturnValue', 'changed', 'B'),
     link('changed', 'ReturnValue', 'changedif', 'Condition'), link('active', 'ReturnValue', 'notify', 'Value')]))

ns = [get('level', 'CurrentLevel'), call('l2', 'EqualEqual_IntInt', MATH, B=2),
      call('choose', 'SelectString', MATH, A='bL2CheckpointReached', B='bL3CheckpointReached'),
      call('apply', 'ApplyEvent'), node('accepted', 'branch'), put('transform', 'CheckpointTransform'),
      put('checkpointlevel', 'CheckpointLevel'), put('valid', 'HasCheckpoint', True), call('save', 'SaveProgress'),
      node('ok', 'result', Accepted=True)]
ls = flow('entry', 'apply', 'accepted', 'transform', 'checkpointlevel', 'valid', 'save', 'ok') + [
      link('level', 'CurrentLevel', 'l2', 'A'), link('l2', 'ReturnValue', 'choose', 'bPickA'),
      link('choose', 'ReturnValue', 'apply', 'EventName'), link('apply', 'Accepted', 'accepted', 'Condition'),
      link('accepted', 'else', 'result', 'execute'), link('entry', 'Transform', 'transform', 'CheckpointTransform'),
      link('level', 'CurrentLevel', 'checkpointlevel', 'CheckpointLevel')]
graphs.append(graph('RecordCheckpoint', ns, ls))

for action in ['Save', 'Load']:
    ns = [get('slot', 'SaveSlotName'), node('cast', 'cast', owner=SAVE)]
    if action == 'Save':
        ns += [call('object', 'CreateSaveGameObject', GAME, SaveGameClass=SAVE), call('disk', 'SaveGameToSlot', GAME), put('status', 'LastSaveSucceeded')]
        ls = flow('entry', 'object', 'cast') + [link('object', 'ReturnValue', 'cast', 'Object')]
    else:
        ns += [call('object', 'LoadGameFromSlot', GAME), get('schema', 'SchemaVersion', SAVE),
               call('version', 'EqualEqual_IntInt', MATH, B=1), node('supported', 'branch'), node('ok', 'result', Succeeded=True)]
        ls = flow('entry', 'object', 'cast', 'supported') + [link('slot', 'SaveSlotName', 'object', 'SlotName'),
              link('object', 'ReturnValue', 'cast', 'Object'), link('cast', 'AsBP Quest Save', 'schema', 'self'),
              link('schema', 'SchemaVersion', 'version', 'A'), link('version', 'ReturnValue', 'supported', 'Condition'),
              link('supported', 'else', 'result', 'execute')]
    ls.append(link('cast', 'CastFailed', 'result', 'execute'))
    previous = 'cast' if action=='Save' else 'supported'
    for i, v in enumerate(DATA):
        name = v['name']; p = 'field'+str(i)
        ns += [get(p+'get', name, '' if action=='Save' else SAVE), put(p+'set', name, owner=SAVE if action=='Save' else '')]
        ls += flow(previous, p+'set') + [link(p+'get', name, p+'set', name),
              link('cast', 'AsBP Quest Save', p+('set' if action=='Save' else 'get'), 'self')]
        previous = p+'set'
    if action == 'Save':
        ls += flow(previous, 'disk', 'status', 'result') + [link('cast', 'AsBP Quest Save', 'disk', 'SaveGameObject'),
              link('slot', 'SaveSlotName', 'disk', 'SlotName'), link('disk', 'ReturnValue', 'status', 'LastSaveSucceeded'),
              link('disk', 'ReturnValue', 'result', 'Succeeded')]
    else:
        ns += [put('resettransient', 'bL2InJumpArea', False), call('notify', 'NotifyChanged', StateName='ProgressLoaded', Value=True)]
        ls += flow(previous, 'resettransient', 'notify', 'ok')
    graphs.append(graph(action+'Progress', ns, ls))

ns, ls, previous = [], [], 'entry'
for i, v in enumerate(DATA):
    p='reset'+str(i)
    ns.append(put(p, v['name'], v.get('default', '(Rotation=(X=0,Y=0,Z=0,W=1),Translation=(X=0,Y=0,Z=0),Scale3D=(X=1,Y=1,Z=1))')))
    ls += flow(previous, p); previous=p
ns.append(call('notify', 'NotifyChanged', StateName='ProgressReset', Value=True)); ls += flow(previous, 'notify')
graphs.append(graph('ResetProgress', ns, ls))

OBJECTIVES = [
 ('bL3Completed', True, '旅程完成：水镜小镇的故事暂告一段落。'),
 ('bEnteredMemory', False, '第一章：通过近岸水镜进入记忆。'),
 ('bGateOpened', False, '第一章：寻找并操作水车拉杆。'),
 ('bBoatMoved', False, '第一章：等待小船停靠。'),
 ('bBridgePathOpen', False, '第一章：等待通路开放。'),
 ('bReachedFarBank', False, '第一章：沿通路到达记忆远岸。'),
 ('bL1Completed', False, '第一章：通过远岸水镜返回现实，前往出口。'),
 ('bL2Started', False, '第二章：先与医生交谈。'),
 ('bL2MirrorActive', False, '第二章：操作旧井拉杆，启用水镜。'),
 ('bL2ClueCollected', False, '第二章：进入记忆，越过跳跃区并查看阁楼投递记录。'),
 ('bL2Returned', False, '第二章：通过庭院水镜返回现实。'),
 ('bDoctorTalkFinished', False, '第二章：带着线索与医生交谈。'),
 ('bL2Completed', False, '第二章：前往旧街出口。'),
 ('bL3Started', False, '第三章：进入旧街。'),
 ('bL3Mirror1Active', False, '第三章：打开喷泉水闸。'),
 ('bL3EnteredMemory', False, '第三章：通过入口水镜进入记忆。'),
 ('bL3RouteFound', False, '第三章：找到正确岔路。'),
 ('bL3JumpCompleted', False, '第三章：通过跳跃区域，到达出口庭院。'),
 ('bL3ReturnedToReality', False, '第三章：通过庭院水镜返回现实。')]
ns, ls, previous = [], [], ('entry', 'then')
for i, (flag, when, text) in enumerate(OBJECTIVES):
    p='objective'+str(i); ns += [get(p, flag), node(p+'if', 'branch'), node(p+'return', 'result', Text=text)]
    ls += [link(*previous, p+'if', 'execute'), link(p, flag, p+'if', 'Condition'),
           link(p+'if', 'then' if when else 'else', p+'return', 'execute')]
    previous = p+'if', 'else' if when else 'then'
ns.append(node('finish', 'result', Text='第三章：前往现实终点。')); ls.append(link(*previous, 'finish', 'execute'))
graphs.append(graph('GetObjectiveText', ns, ls))

build('BP_QuestManager', '/Script/Engine.GameInstance',
      variables=DATA + [var('SaveSlotName', 'string', 'WaterMirrorProgress'), var('LastSaveSucceeded'), var('Revision', 'int', 0)],
      functions=functions, graphs=graphs,
      dispatchers=[fn('OnStateChanged', [var('StateName', 'string'), var('Value'), var('Revision', 'int')]),
                   fn('OnLevelCompleted', [var('CompletedLevel', 'int'), var('NextLevel', 'int')])])
unreal.log('JAM_QUEST_BUILD_OK')
