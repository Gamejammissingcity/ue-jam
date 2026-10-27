"""生成独立运行时测试地图；验证实际碰撞、事件绑定与重叠区域相机。"""
import sys
import uuid
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts'))
from BlueprintSpec import *

PLAYER, QUEST = cls('BP_GameplayCharacter'), cls('BP_QuestManager')
ns = [node('begin', 'event', 'ReceiveBeginPlay', ACTOR), call('wait', 'Delay', SYSTEM, Duration=0.5),
      call('pawn', 'GetPlayerCharacter', GAME), node('player', 'cast', owner=PLAYER),
      call('instance', 'GetGameInstance', GAME), node('quest', 'cast', owner=QUEST),
      call('quit', 'ExecuteConsoleCommand', SYSTEM, Command='quit'),
      call('failed', 'PrintString', SYSTEM, InString='JAM_GAMEPLAY_RUNTIME_FAILED', bPrintToLog=True)]
ls = flow('begin', 'wait', 'player', 'quest') + [link('pawn', 'ReturnValue', 'player', 'Object'),
     link('instance', 'ReturnValue', 'quest', 'Object'), link('player', 'CastFailed', 'failed', 'execute'),
     link('quest', 'CastFailed', 'failed', 'execute'), link('failed', 'then', 'quit', 'execute')]
last = 'quest'


def step(n):
    global last
    ns.append(n); ls.append(link(last, 'then', n['id'], 'execute')); last=n['id']; return last


def expect(label, output, pin, wanted=True):
    global last
    p='test'+str(len(ns))
    if not wanted:
        ns.append(call(p+'not', 'Not_PreBool', MATH)); ls.append(link(output, pin, p+'not', 'A')); output,pin=p+'not','ReturnValue'
    ns.extend([node(p, 'branch'), call(p+'ok', 'PrintString', SYSTEM, InString='JAM_PASS '+label, bPrintToLog=True),
               call(p+'fail', 'PrintString', SYSTEM, InString='JAM_FAIL '+label, bPrintToLog=True)])
    ls.extend([link(last, 'then', p, 'execute'), link(output, pin, p, 'Condition'),
               link(p, 'then', p+'ok', 'execute'), link(p, 'else', p+'fail', 'execute'), link(p+'fail', 'then', 'failed', 'execute')])
    last=p+'ok'


def prop_check(label, prop, owner, source, sourcepin, wanted=True):
    p='property'+str(len(ns)); ns.append(get(p, prop, owner)); ls.append(link(source, sourcepin, p, 'self')); expect(label, p, prop, wanted)


def state(name, wanted=True):
    p=step(call('state'+str(len(ns)), 'HasState', QUEST, StateName=name)); ls.append(link('quest','AsBP Quest Manager',p,'self')); expect(name,p,'Value',wanted)


def interact(prop):
    p=step(node('use'+str(len(ns)), 'message', 'Interact', INTERFACE))
    ls.extend([link(prop,prop,p,'self'),link('pawn','ReturnValue',p,'Interactor')])


def teleport(location):
    p=step(call('teleport'+str(len(ns)), 'K2_TeleportTo', ACTOR, DestLocation=location))
    ls.append(link('pawn','ReturnValue',p,'self')); expect('test teleport succeeded',p,'ReturnValue')
    step(call('settle'+str(len(ns)), 'Delay', SYSTEM, Duration=0.3))


references = dict(Mirror=cls('BP_QuestMirror'), Back=cls('BP_QuestMirror'), Gate=cls('BP_QuestAction'), Boat=cls('BP_DemoBoat'),
                  Flow=cls('BP_DemoFlow'), Far=cls('BP_QuestTrigger'), Barrier=ACTOR, OriginalDestination=ACTOR, BlockedDestination=ACTOR, ZoneB=cls('BP_JumpArea'))
for name in references:
    ns.append(get(name,name))
slot='__JamRuntime_'+uuid.uuid4().hex
p=step(put('slot','SaveSlotName',slot,QUEST)); ls.append(link('quest','AsBP Quest Manager',p,'self'))
p=step(call('reset','ResetProgress',QUEST));ls.append(link('quest','AsBP Quest Manager',p,'self'))
prop_check('initial first person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character',False)
interact('Gate'); state('bGateOpened',False)
p=step(put('blockeddest','Destination',owner=cls('BP_QuestMirror')))
ls += [link('Mirror','Mirror',p,'self'),link('BlockedDestination','BlockedDestination',p,'Destination')]
interact('Mirror')
prop_check('blocked landing rejected','LastTeleportSucceeded',cls('BP_QuestMirror'),'Mirror','Mirror',False)
state('bEnteredMemory',False)
p=step(put('restoredest','Destination',owner=cls('BP_QuestMirror')))
ls += [link('Mirror','Mirror',p,'self'),link('OriginalDestination','OriginalDestination',p,'Destination')]
interact('Mirror'); state('bEnteredMemory')
prop_check('mirror succeeds','LastTeleportSucceeded',cls('BP_QuestMirror'),'Mirror','Mirror')
ns += [call('controller','GetPlayerController',GAME),call('rotation','GetControlRotation','/Script/Engine.Controller'),
       call('targetrot','K2_GetActorRotation',ACTOR),call('sameyaw','EqualEqual_RotatorRotator',MATH,ErrorTolerance=0.5)]
ls += [link('controller','ReturnValue','rotation','self'),link('OriginalDestination','OriginalDestination','targetrot','self'),
       link('rotation','ReturnValue','sameyaw','A'),link('targetrot','ReturnValue','sameyaw','B')]
expect('controller matches arrival rotation','sameyaw','ReturnValue')
interact('Gate'); state('bGateOpened')
ns.append(get('eventcount','EventCount',cls('BP_DemoFlow')));ls.append(link('Flow','Flow','eventcount','self'))
p=step(put('remember','SavedEventCount'));ls.append(link('eventcount','EventCount',p,'SavedEventCount'))
interact('Gate')
ns += [get('remembered','SavedEventCount'),call('unchanged','EqualEqual_IntInt',MATH)]
ls += [link('remembered','SavedEventCount','unchanged','A'),link('eventcount','EventCount','unchanged','B')]
expect('repeated lever does not broadcast','unchanged','ReturnValue')
interact('Boat'); state('bBoatMoved',False)
prop_check('boat waits for visible movement','Pending',cls('BP_QuestAction'),'Boat','Boat')
step(call('animation','Delay',SYSTEM,Duration=1.5));state('bBoatMoved');state('bBridgePathOpen')
ns.append(call('collision','GetActorEnableCollision',ACTOR));ls.append(link('Barrier','Barrier','collision','self'))
expect('event removes physical barrier','collision','ReturnValue',False)
p=step(call('nonplayer','TryTrigger',cls('BP_QuestTrigger')))
ls += [link('Far','Far',p,'self'),link('OriginalDestination','OriginalDestination',p,'Interactor')]
expect('non-player cannot activate trigger',p,'Accepted',False)
teleport('(X=4500,Y=0,Z=100)');state('bReachedFarBank')
interact('Back');prop_check('return mirror succeeds','LastTeleportSucceeded',cls('BP_QuestMirror'),'Back','Back')
prop_check('return restores first person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character',False)
teleport('(X=550,Y=400,Z=100)');state('bL1Completed')
ns += [get('completed','CompletedCount',cls('BP_DemoFlow')),call('once','EqualEqual_IntInt',MATH,B=1)]
ls += [link('Flow','Flow','completed','self'),link('completed','CompletedCount','once','A')]
expect('completion dispatcher fires once','once','ReturnValue')
teleport('(X=7000,Y=0,Z=100)');prop_check('enter first zone enables third person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character');state('bL2InJumpArea')
teleport('(X=7200,Y=0,Z=100)');prop_check('overlap remains third person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character')
teleport('(X=7400,Y=0,Z=100)');prop_check('leaving only one zone keeps third person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character')
p=step(call('destroyzone','K2_DestroyActor',ACTOR));ls.append(link('ZoneB','ZoneB',p,'self'))
step(call('cleanupwait','Delay',SYSTEM,Duration=0.2))
prop_check('destroying final zone restores first person','ThirdPerson',PLAYER,'player','AsBP Gameplay Character',False);state('bL2InJumpArea',False)
step(call('delete','DeleteGameInSlot',GAME,SlotName=slot))
step(call('passed','PrintString',SYSTEM,InString='JAM_GAMEPLAY_RUNTIME_OK',bPrintToLog=True));ls.append(link(last,'then','quit','execute'))
build('BP_GameplayRuntimeTest',variables=[var(name,'object',owner=owner) for name,owner in references.items()]+[var('SavedEventCount','int',0)],graphs=[graph('EventGraph',ns,ls)])

assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
path=ROOT+'/L_GameplayRuntimeTest'
if not assets.does_asset_exist(path):
    assert assets.duplicate_asset(ROOT+'/L_IntegrationLab',path)
    assert levels.load_level(path)
    objects={a.get_actor_label():a for a in actors.get_all_level_actors()}
    driver=actors.spawn_actor_from_class(unreal.load_class(None,cls('BP_GameplayRuntimeTest')),unreal.Vector())
    mapping={'Mirror':'进入记忆水镜','Back':'返回现实水镜','Gate':'水车拉杆','Boat':'小船移动示例','Flow':'事件订阅示例','Far':'记忆远岸触发',
             'Barrier':'通路阻挡_小船停靠后移除','OriginalDestination':'记忆安全落点'}
    for key,label in mapping.items():driver.set_editor_property(key,objects[label])
    objects['记忆安全落点'].set_actor_rotation(unreal.Rotator(0,90,0),False)
    blocked=actors.spawn_actor_from_class(unreal.TargetPoint,unreal.Vector(6000,1000,100))
    blocker=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(6000,1000,100))
    blocker.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));blocker.set_actor_scale3d(unreal.Vector(10,10,10))
    driver.set_editor_property('BlockedDestination',blocked)
    floor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(7200,0,-50))
    floor.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(unreal.Vector(20,20,1))
    for name,x in [('ZoneA',7000),('ZoneB',7300)]:
        zone=actors.spawn_actor_from_class(unreal.load_class(None,cls('BP_JumpArea')),unreal.Vector(x,0,200))
        zone.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(250,300,250))
        if name=='ZoneB':driver.set_editor_property('ZoneB',zone)
    assert levels.save_current_level()
unreal.log('JAM_GAMEPLAY_RUNTIME_BUILD_OK')
