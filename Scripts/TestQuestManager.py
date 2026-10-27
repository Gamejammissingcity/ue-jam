"""直接执行保存后的蓝图：验证越级、重复事件、通关条件、真实存档及回调。

只使用随机测试存档槽，结束后清理；不读取或覆盖玩家存档。
"""
import json
import uuid
from pathlib import Path
import unreal

ROOT = '/Game/Jam/Gameplay'
results = []
slot = '__JamAutomation_' + uuid.uuid4().hex
manager_class = unreal.load_class(None, ROOT + '/BP_QuestManager.BP_QuestManager_C')
assert manager_class, '任务系统资产不存在'
manager = unreal.new_object(manager_class)
manager.set_editor_property('SaveSlotName', slot)


def check(name, passed):
    results.append(dict(test=name, passed=bool(passed)))
    if not passed:
        raise AssertionError(name)


def invoke(name, *args):
    return manager.call_method(name, args=args)


def event(name, accepted=True):
    check(('接受事件：' if accepted else '拒绝事件：') + name, invoke('ApplyEvent', name) == accepted)


def state(name):
    return invoke('HasState', name)


try:
    check('初始章节为第一章', manager.get_editor_property('CurrentLevel') == 1)
    check('未知状态返回 false', not state('not_a_real_state'))
    event('bL3JumpCompleted', False)
    event('bL1Completed', False)
    event('bBoatMoved', False)
    check('第一章不能空手通关', not invoke('TryCompleteLevel', 1, True))
    check('无存档时加载返回 false', not invoke('LoadProgress'))
    invoke('SetMemoryWorld', True)
    check('水镜成功后记录进入记忆', state('bEnteredMemory'))
    event('bGateOpened')
    revision = manager.get_editor_property('Revision')
    event('bGateOpened', False)
    check('重复拉杆不再广播状态事件', manager.get_editor_property('Revision') == revision)
    event('bBoatMoved')
    event('bBridgePathOpen')
    event('bReachedFarBank')
    check('记忆世界不能通过现实出口', not invoke('TryCompleteLevel', 1, True))
    invoke('SetMemoryWorld', False)
    check('未处于出口不能通关', not invoke('TryCompleteLevel', 1, False))
    check('第一章正确通关', invoke('TryCompleteLevel', 1, True))
    check('章节推进至第二章', manager.get_editor_property('CurrentLevel') == 2)
    check('通关已写入真实存档', manager.get_editor_property('LastSaveSucceeded') and unreal.GameplayStatics.does_save_game_exist(slot, 0))
    check('旧出口不能重复推进章节', not invoke('TryCompleteLevel', 1, True))
    event('bL2Started')
    event('bDoctorTalkFinished', False)
    event('bL2MirrorActive')
    invoke('SetMemoryWorld', True)
    invoke('SetJumpArea', True)
    check('第二章跳跃区记录进入', state('bL2InJumpArea'))
    invoke('SetJumpArea', False)
    check('离开跳跃区清除临时状态', not state('bL2InJumpArea'))
    transform = unreal.Transform(location=unreal.Vector(123, 456, 789))
    check('记录检查点及位置', invoke('RecordCheckpoint', transform))
    check('检查点归属当前章节', manager.get_editor_property('CheckpointLevel') == 2)
    invoke('SetMemoryWorld', False)
    check('没有线索不能结束第二章', not invoke('TryCompleteLevel', 2, True))
    invoke('SetMemoryWorld', True)
    event('bL2ClueCollected')
    event('bL2ClueCollected', False)
    invoke('SetMemoryWorld', False)
    check('返回现实有状态记录', state('bL2Returned'))
    check('没有完成医生对话不能通关', not invoke('TryCompleteLevel', 2, True))
    event('bDoctorTalkFinished')
    check('第二章正确通关', invoke('TryCompleteLevel', 2, True))
    event('bL3Started')
    event('bL3Mirror1Active')
    invoke('SetMemoryWorld', True)
    event('bL3JumpCompleted', False)
    event('bL3RouteFound')
    check('第三章可以登记独立检查点', invoke('RecordCheckpoint', transform))
    invoke('SetMemoryWorld', False)
    check('未通过跳跃不能结束第三章', not invoke('TryCompleteLevel', 3, True))
    invoke('SetMemoryWorld', True)
    event('bL3JumpCompleted')
    check('未回现实不能结束第三章', not invoke('TryCompleteLevel', 3, True))
    invoke('SetMemoryWorld', False)
    check('第三章正确通关', invoke('TryCompleteLevel', 3, True))
    check('结局不可重复触发', not invoke('TryCompleteLevel', 3, True))
    check('结局任务提示为中文', '旅程完成' in invoke('GetObjectiveText'))
    invoke('ResetProgress')
    check('新游戏清空进度', manager.get_editor_property('CurrentLevel') == 1 and not state('bL3Completed'))
    check('可加载此前真实磁盘存档', invoke('LoadProgress'))
    check('三章进度恢复完整', state('bL1Completed') and state('bL2Completed') and state('bL3Completed'))
    check('检查点随存档恢复', manager.get_editor_property('HasCheckpoint') and manager.get_editor_property('CheckpointLevel') == 3)
    loaded = manager.get_editor_property('CheckpointTransform').translation
    check('检查点坐标未丢失', (loaded - unreal.Vector(123, 456, 789)).length() < 0.01)
    # 新实例模拟重新启动，不依赖同一个对象的残留值。
    reloaded = unreal.new_object(manager_class)
    reloaded.set_editor_property('SaveSlotName', slot)
    check('新实例可读档', reloaded.call_method('LoadProgress'))
    check('新实例恢复完成状态', reloaded.call_method('HasState', args=('bL3Completed',)))
    check('新实例没有遗留跳跃相机状态', not reloaded.call_method('HasState', args=('bL2InJumpArea',)))
finally:
    unreal.GameplayStatics.delete_game_in_slot(slot, 0)
    Path(unreal.Paths.project_dir(), 'Artifacts', 'quest-tests.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
unreal.log('JAM_QUEST_TESTS_OK ' + str(len(results)))
