"""B 可复用节点预设；只创建缺失资产，不打开、生成或保存任何地图。"""
import unreal

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
parent = unreal.load_class(None, '/Script/WaterMirrorTown.WMNode')
assert parent
for name, kind, label in [
    ('BP_WaterMirror', unreal.WMKind.MIRROR, '水镜'),
    ('BP_Checkpoint', unreal.WMKind.CHECKPOINT, '检查点'),
    ('BP_FallVolume', unreal.WMKind.FALL, '跌落恢复区'),
    ('BP_OfflineNPC', unreal.WMKind.NPC, '交谈'),
    ('BP_Evidence', unreal.WMKind.CLUE, '查看线索'),
    ('BP_JumpArea', unreal.WMKind.JUMP_ZONE, '跳跃镜头区域'),
]:
    folder = '/Game/WaterMirrorTown/Core'
    if assets.does_asset_exist(folder + '/' + name):
        blueprint = assets.load_asset(folder + '/' + name)
        cdo = unreal.get_default_object(blueprint.generated_class())
        assert cdo.get_editor_property('kind') == kind, name + ': 类型不符，请人工检查，脚本不会覆盖'
        unreal.log('保留已有公共预设：' + name)
        continue
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', parent)
    blueprint = tools.create_asset(name, folder, unreal.Blueprint, factory)
    assert blueprint
    cdo = unreal.get_default_object(blueprint.generated_class())
    cdo.set_editor_property('kind', kind)
    cdo.set_editor_property('display_name', label)
    assert assets.save_loaded_asset(blueprint)
unreal.log('WM_B_PREFABS_READY')
