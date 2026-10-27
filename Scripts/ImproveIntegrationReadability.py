"""调整现有联调地图的照明、中文提示和提示牌；不改变关卡任务逻辑。

先备份并锁定地图与 GameMode。首次字体导入需要完整 Slate 初始化，使用
-ExecutePythonScript 与 -RenderOffscreen 运行，不使用 Python commandlet 导入字体。
"""
import sys
from pathlib import Path
import unreal
sys.path.insert(0, str(Path(unreal.Paths.project_dir()) / 'Scripts'))
from BlueprintSpec import *

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
UI = '/Game/Jam/UI/Readability'
font_path = UI + '/F_Chinese_Font'
if not assets.does_asset_exist(font_path):
    factory = unreal.FontFileImportFactory()
    factory.set_editor_property('batch_create_font_asset', unreal.BatchCreateFontAsset.YES)
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', str(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_content_dir())) / 'Slate/Fonts/DroidSansFallback.ttf'))
    task.set_editor_property('destination_path', UI)
    task.set_editor_property('destination_name', 'F_Chinese')
    task.set_editor_property('automated', True)
    task.set_editor_property('factory', factory)
    task.set_editor_property('save', True)
    tools.import_asset_tasks([task])
font = unreal.load_asset(font_path)
assert font, '中文字体导入失败'
if font.get_editor_property('legacy_font_size') != 24:
    font.set_editor_property('legacy_font_size', 24)
assets.save_loaded_asset(font)

for source in (Path(unreal.Paths.project_dir()) / 'Content/Jam/UI/Readability/Source').glob('*.png'):
    if not assets.does_asset_exist(UI + '/' + source.stem):
        task = unreal.AssetImportTask()
        for key, value in dict(filename=str(source), destination_path=UI, automated=True, save=True).items():
            task.set_editor_property(key, value)
        tools.import_asset_tasks([task])

build('BP_ReadableSign', components=[dict(name='Sign', **{'class': '/Script/Engine.BillboardComponent'})])
HUD = '/Script/Engine.HUD'
PLAYER = cls('BP_GameplayCharacter')
QUEST = cls('BP_QuestManager')
font_ref = font_path + '.F_Chinese_Font'
ns = [node('draw', 'event', 'ReceiveDrawHUD', HUD),
      call('panel', 'DrawRect', HUD, RectColor='(R=0.01,G=0.025,B=0.04,A=0.85)', ScreenX=20, ScreenY=20, ScreenW=850, ScreenH=115),
      call('title', 'DrawText', HUD, Text='公共功能试玩 · 第一关', Font=font_ref, ScreenX=40, ScreenY=28, Scale=1.0, TextColor='(R=1,G=1,B=1,A=1)'),
      call('help', 'DrawText', HUD, Text='WASD 移动  |  鼠标转向  |  空格跳跃  |  E 交互', Font=font_ref, ScreenX=40, ScreenY=65, Scale=0.8, TextColor='(R=0.7,G=0.9,B=1,A=1)'),
      call('instance', 'GetGameInstance', GAME), node('quest', 'cast', owner=QUEST), call('objective', 'GetObjectiveText', QUEST),
      get('level', 'CurrentLevel', QUEST), call('finished', 'Greater_IntInt', MATH, B=1),
      call('choose', 'SelectString', MATH, A='本关演示完成！可以停止试玩；正式第二关尚未接入。'),
      call('goal', 'DrawText', HUD, Font=font_ref, ScreenX=40, ScreenY=100, Scale=0.75, TextColor='(R=0.45,G=1,B=0.75,A=1)'),
      call('cx', 'Multiply_DoubleDouble', MATH, B=0.5), call('cy', 'Multiply_DoubleDouble', MATH, B=0.5),
      call('cx0','Subtract_DoubleDouble',MATH,B=5),call('cx1','Add_DoubleDouble',MATH,B=5),
      call('cy0','Subtract_DoubleDouble',MATH,B=5),call('cy1','Add_DoubleDouble',MATH,B=5),
      call('cross','DrawLine',HUD,LineColor='(R=1,G=1,B=1,A=1)',LineThickness=1.5),
      call('vertical','DrawLine',HUD,LineColor='(R=1,G=1,B=1,A=1)',LineThickness=1.5),
      call('pawn', 'GetPlayerPawn', GAME), node('player', 'cast', owner=PLAYER), get('available', 'CanInteract', PLAYER), node('promptif', 'branch'),
      get('prompt', 'CurrentPrompt', PLAYER), call('bottom', 'Subtract_DoubleDouble', MATH, B=90),
      call('hintbg', 'DrawRect', HUD, RectColor='(R=0.01,G=0.025,B=0.04,A=0.9)', ScreenX=30, ScreenW=600, ScreenH=48),
      call('hint', 'DrawText', HUD, Font=font_ref, ScreenX=45, Scale=1.0, TextColor='(R=1,G=0.9,B=0.5,A=1)')]
ls = flow('draw','panel','title','help','quest','objective','goal','cross','vertical','player','promptif','hintbg','hint') + [
    link('instance','ReturnValue','quest','Object'), link('quest','AsBP Quest Manager','objective','self'), link('quest','AsBP Quest Manager','level','self'),
    link('level','CurrentLevel','finished','A'), link('finished','ReturnValue','choose','bPickA'), link('objective','Text','choose','B'), link('choose','ReturnValue','goal','Text'),
    link('draw','SizeX','cx','A'), link('draw','SizeY','cy','A'),
    link('cx','ReturnValue','cx0','A'),link('cx','ReturnValue','cx1','A'),link('cy','ReturnValue','cy0','A'),link('cy','ReturnValue','cy1','A'),
    link('cx0','ReturnValue','cross','StartScreenX'),link('cx1','ReturnValue','cross','EndScreenX'),
    link('cy','ReturnValue','cross','StartScreenY'),link('cy','ReturnValue','cross','EndScreenY'),
    link('cx','ReturnValue','vertical','StartScreenX'),link('cx','ReturnValue','vertical','EndScreenX'),
    link('cy0','ReturnValue','vertical','StartScreenY'),link('cy1','ReturnValue','vertical','EndScreenY'),
    link('pawn','ReturnValue','player','Object'), link('player','AsBP Gameplay Character','available','self'), link('available','CanInteract','promptif','Condition'),
    link('player','AsBP Gameplay Character','prompt','self'), link('prompt','CurrentPrompt','hint','Text'), link('draw','SizeY','bottom','A'),
    link('bottom','ReturnValue','hintbg','ScreenY'), link('bottom','ReturnValue','hint','ScreenY')]
build('BP_ReadableHUD', HUD, graphs=[graph('EventGraph',ns,ls)])
mode = unreal.load_asset(ROOT + '/BP_GameplayMode')
unreal.get_default_object(mode.generated_class()).set_editor_property('hud_class', unreal.load_class(None, cls('BP_ReadableHUD')))
assets.save_loaded_asset(mode)

assert levels.load_level(ROOT + '/L_IntegrationLab')
objects = {a.get_actor_label():a for a in actors.get_all_level_actors()}
# 提示牌改为原生 Billboard，在任意观察方向都保持正面可读。
for actor in list(actors.get_all_level_actors()):
    if isinstance(actor, unreal.TextRenderActor) or actor.get_actor_label().startswith('中文提示_') or actor.get_actor_label().startswith('试玩照明_'):
        actors.destroy_actor(actor)
boards = [('Welcome',(0,100,185),0.35), ('MirrorIn',(250,0,265),0.24), ('Gate',(3700,-220,150),0.24),
          ('Boat',(4050,-220,145),0.27), ('FarBank',(4500,0,250),0.25), ('MirrorOut',(4700,0,265),0.24), ('Exit',(600,400,240),0.25)]
for name, pos, scale in boards:
    obj=actors.spawn_actor_from_class(unreal.load_class(None,cls('BP_ReadableSign')),unreal.Vector(*pos))
    obj.set_actor_label('中文提示_'+name)
    component=obj.get_component_by_class(unreal.BillboardComponent)
    component.set_sprite(unreal.load_asset(UI+'/T_Guide_'+name))
    component.set_hidden_in_game(False)
    component.set_visibility(True)
    component.set_editor_property('is_screen_size_scaled',False)
    component.set_relative_scale3d(unreal.Vector(scale,scale,scale))

for label, prompt in [('进入记忆水镜','[E] 进入记忆'),('水车拉杆','[E] 打开水闸'),('小船移动示例','[E] 启动小船'),('返回现实水镜','[E] 返回现实'),('临时讲解NPC','[E] 查看试玩说明')]:
    objects[label].set_editor_property('Prompt',prompt)
objects['临时讲解NPC'].set_editor_property('Dialogue','先进入水镜，再打开水闸、启动小船。等通路开放后到达远岸，通过另一面水镜返回现实，最后走到绿色出口。')

for obj in actors.get_all_level_actors():
    if isinstance(obj,unreal.DirectionalLight):
        comp=obj.get_component_by_class(unreal.DirectionalLightComponent)
        comp.set_intensity(10000)
        comp.set_editor_property('atmosphere_sun_light',True)
        comp.set_editor_property('light_source_angle',3.0)
        obj.set_actor_rotation(unreal.Rotator(pitch=-55,yaw=-25,roll=0),False)
    if isinstance(obj,unreal.SkyLight):
        comp=obj.get_component_by_class(unreal.SkyLightComponent)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_intensity(1.5)
        comp.set_editor_property('real_time_capture',True)
sky=actors.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector())
sky.set_actor_label('试玩照明_天空')
for label, pos in [('现实',(0,0,380)),('记忆',(4000,0,380))]:
    fill=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*pos))
    fill.set_actor_label('试玩照明_补光'+label)
    light=fill.get_component_by_class(unreal.PointLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS)
    light.set_intensity(60000)
    light.set_attenuation_radius(1800)
    light.set_cast_shadows(False)
    light.set_light_color(unreal.LinearColor(0.85,0.92,1,1))
post=actors.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector())
post.set_actor_label('试玩照明_固定曝光')
post.set_editor_property('unbound',True)
settings=post.get_editor_property('settings')
for key,value in {'override_auto_exposure_method':True,'auto_exposure_method':unreal.AutoExposureMethod.AEM_MANUAL,
                  'override_auto_exposure_apply_physical_camera_exposure':True,'auto_exposure_apply_physical_camera_exposure':False,
                  'override_auto_exposure_bias':True,'auto_exposure_bias':-12.0,
                  'override_bloom_intensity':True,'bloom_intensity':0.15}.items():
    settings.set_editor_property(key,value)
post.set_editor_property('settings',settings)

def material(name, color):
    path=UI+'/'+name
    if assets.does_asset_exist(path):return unreal.load_asset(path)
    mat=tools.create_asset(name,UI,unreal.Material,unreal.MaterialFactoryNew())
    expr=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector)
    expr.set_editor_property('constant',unreal.LinearColor(*color))
    unreal.MaterialEditingLibrary.connect_material_property(expr,'',unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat
colors={'M_Floor':(0.55,0.65,0.7,1),'M_Memory':(0.4,0.6,0.5,1),'M_Wall':(0.4,0.45,0.5,1),
        'M_Mirror':(0.02,0.35,0.8,1),'M_Gate':(0.9,0.5,0.03,1),'M_Boat':(0.5,0.18,0.045,1),'M_Exit':(0.05,0.65,0.25,1)}
mats={key:material(key,value) for key,value in colors.items()}
for obj in actors.get_all_level_actors():
    label=obj.get_actor_label(); mesh=obj.get_component_by_class(unreal.StaticMeshComponent)
    if not mesh:continue
    key='M_Wall'
    if label=='现实测试区域':key='M_Floor'
    elif label=='记忆测试区域':key='M_Memory'
    elif '水镜' in label:key='M_Mirror'
    elif label=='水车拉杆':key='M_Gate'
    elif label=='小船移动示例':key='M_Boat'
    elif label=='现实出口地面标记':key='M_Exit'
    mesh.set_material(0,mats[key])
if '现实出口地面标记' not in objects:
    exit_mark=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(550,400,2))
    exit_mark.set_actor_label('现实出口地面标记')
    exit_mark.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'))
    exit_mark.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    exit_mark.static_mesh_component.set_material(0,mats['M_Exit'])
    exit_mark.set_actor_scale3d(unreal.Vector(1.3,3,0.025))
assert levels.save_current_level()
unreal.log('JAM_READABILITY_OK')
