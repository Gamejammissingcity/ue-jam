"""第一关公共接口联调场景：真实交互、水镜、移动完成事件、通路和出口。

这是程序测试场景，不替代队友的正式白盒；仅在资产不存在时创建。
"""
import sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts'))
from BlueprintSpec import ROOT, LEGACY, cls

path = ROOT + '/L_IntegrationLab'
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if assets.does_asset_exist(path):
    raise RuntimeError('联调地图已经存在，保留现有工作：' + path)
assert levels.new_level(path)
cube = unreal.load_asset('/Engine/BasicShapes/Cube')


def box(label, pos, scale):
    obj = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*pos))
    obj.set_actor_label(label)
    obj.static_mesh_component.set_static_mesh(cube)
    obj.set_actor_scale3d(unreal.Vector(*scale))
    return obj


def spawn(name, label, pos, **properties):
    obj = actors.spawn_actor_from_class(unreal.load_class(None, cls(name)), unreal.Vector(*pos))
    obj.set_actor_label(label)
    for key, value in properties.items():
        obj.set_editor_property(key, value)
    return obj


def body(obj, scale):
    mesh = obj.get_component_by_class(unreal.StaticMeshComponent)
    mesh.set_static_mesh(cube)
    mesh.set_relative_scale3d(unreal.Vector(*scale))
    mesh.set_collision_profile_name('BlockAll')


def target(label, pos, yaw=0):
    obj = actors.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*pos), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    obj.set_actor_label(label)
    return obj


def sign(text, pos):
    obj = actors.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(*pos), unreal.Rotator(pitch=0, yaw=180, roll=0))
    obj.text_render.set_text(text)
    obj.text_render.set_world_size(25)
    obj.set_actor_label('临时引导_' + text)


box('现实测试区域', (0, 0, -50), (14, 14, 1))
box('记忆测试区域', (4000, 0, -50), (18, 20, 1))
for center, half_x, half_y in [(0, 700, 700), (4000, 900, 1000)]:
    for direction in [-1, 1]:
        box('边界墙', (center + direction * half_x, 0, 250), (0.3, half_y/50, 5))
        box('边界墙', (center, direction * half_y, 250), (half_x/50, 0.3, 5))
actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-300, 0, 100))
entry_target = target('记忆安全落点', (3500, 0, 100), 0)
return_target = target('现实安全落点', (300, 400, 100), 0)
entry = spawn('BP_QuestMirror', '进入记忆水镜', (250, 0, 100), Destination=entry_target, Prompt='[E] Enter memory')
body(entry, (0.2, 1.4, 2))
gate = spawn('BP_QuestAction', '水车拉杆', (3700, -220, 60), EventName='bGateOpened', Prompt='[E] Open gate')
body(gate, (0.5, 0.5, 1.2))
boat_target = target('小船停靠位', (4200, -220, 50))
boat = spawn('BP_DemoBoat', '小船移动示例', (4000, -220, 50), EventName='bBoatMoved',
             Prompt='[E] Move boat', WaitForAnimation=True, MoveTarget=boat_target)
body(boat, (1.5, 1, 0.4))
barrier = box('通路阻挡_小船停靠后移除', (4350, 0, 200), (0.2, 20, 4))
spawn('BP_DemoFlow', '事件订阅示例', (0, 0, 0), Barrier=barrier)
far = spawn('BP_QuestTrigger', '记忆远岸触发', (4500, 0, 150), EventName='bReachedFarBank')
far.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(70, 950, 200))
back = spawn('BP_QuestMirror', '返回现实水镜', (4700, 0, 100), ToMemory=False, RequiredState='bReachedFarBank',
             Destination=return_target, Prompt='[E] Return to reality')
body(back, (0.2, 1.4, 2))
exit_actor = spawn('BP_QuestTrigger', '第一关现实出口', (550, 400, 150), CompletesLevel=True)
exit_actor.get_component_by_class(unreal.BoxComponent).set_box_extent(unreal.Vector(65, 150, 200))
npc = actors.spawn_actor_from_class(unreal.load_class(None, LEGACY + '/BP_NPCPrototype.BP_NPCPrototype_C'), unreal.Vector(-50, -250, 80))
npc.set_actor_label('临时讲解NPC')
npc.set_editor_property('Dialogue', 'Integration demo: enter mirror, open gate, move boat, cross to the far bank, return and reach the exit.')
body(npc, (0.7, 0.7, 1.6))
sign('Integration demo - not a finished level', (0, 0, 300))
sign('1. Mirror -> 2. Gate -> 3. Boat -> 4. Far bank', (3750, 150, 280))
sign('Return through the mirror, then walk to the exit', (4500, 200, 280))
sign('Reality exit: complete chapter 1', (600, 400, 260))
light = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 600))
light.set_actor_rotation(unreal.Rotator(pitch=-50, yaw=-30, roll=0), False)
actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', unreal.load_class(None, cls('BP_GameplayMode')))
assert levels.save_current_level()
unreal.log('JAM_INTEGRATION_MAP_OK')
