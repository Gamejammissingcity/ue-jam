"""创建临时离屏截图夹具；核对画面后删除 Content/__VisualQA，不加入仓库。"""
import sys
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import BlueprintSpec as b
from BlueprintSpec import *
previous_root=b.ROOT
b.ROOT='/Game/__VisualQA'
output=Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))/'Artifacts'
output.mkdir(parents=True,exist_ok=True)
def shot(name):
    return f'HighResShot 1280x720 filename="{(output/name).as_posix()}"'
MIRROR='/Game/Jam/Gameplay/BP_QuestMirror.BP_QuestMirror_C'
ns=[node('begin','event','ReceiveBeginPlay',ACTOR),call('warmup','Delay',SYSTEM,Duration=12),
    call('spawnshot','ExecuteConsoleCommand',SYSTEM,Command=shot('readability-spawn.png')),
    call('wait','Delay',SYSTEM,Duration=3),call('pawn','GetPlayerCharacter',GAME),get('mirror','Mirror'),
    node('use','message','Interact',INTERFACE),call('settle','Delay',SYSTEM,Duration=2),
    call('pc','GetPlayerController',GAME),call('camera','GetPlayerCameraManager',GAME),
    call('eye','GetCameraLocation','/Script/Engine.PlayerCameraManager'),get('gate','Gate'),
    call('location','K2_GetActorLocation',ACTOR),call('look','FindLookAtRotation',MATH),
    call('aim','SetControlRotation','/Script/Engine.Controller'),call('focuswait','Delay',SYSTEM,Duration=1),
    call('memoryshot','ExecuteConsoleCommand',SYSTEM,Command=shot('readability-memory.png')),
    call('flush','Delay',SYSTEM,Duration=3),call('quit','ExecuteConsoleCommand',SYSTEM,Command='quit')]
ls=flow('begin','warmup','spawnshot','wait','use','settle','aim','focuswait','memoryshot','flush','quit')+[
    link('mirror','Mirror','use','self'),link('pawn','ReturnValue','use','Interactor'),link('camera','ReturnValue','eye','self'),
    link('gate','Gate','location','self'),link('eye','ReturnValue','look','Start'),link('location','ReturnValue','look','Target'),
    link('pc','ReturnValue','aim','self'),link('look','ReturnValue','aim','NewRotation')]
try:
    b.build('BP_Capture',variables=[var('Mirror','object',owner=MIRROR),var('Gate','object',owner=ACTOR)],graphs=[graph('EventGraph',ns,ls)])
finally:
    b.ROOT=previous_root
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert not assets.does_asset_exist('/Game/__VisualQA/L_Capture'), '临时截图地图已经存在，请先检查并清理自己的旧夹具'
assert assets.duplicate_asset('/Game/Jam/Gameplay/L_IntegrationLab','/Game/__VisualQA/L_Capture')
assert levels.load_level('/Game/__VisualQA/L_Capture')
objects={a.get_actor_label():a for a in actors.get_all_level_actors()}
driver=actors.spawn_actor_from_class(unreal.load_class(None,'/Game/__VisualQA/BP_Capture.BP_Capture_C'),unreal.Vector())
driver.set_editor_property('Mirror',objects['进入记忆水镜'])
driver.set_editor_property('Gate',objects['水车拉杆'])
assert levels.save_current_level()
unreal.log('JAM_VISUAL_CAPTURE_READY')
