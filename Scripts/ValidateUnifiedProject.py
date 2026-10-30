"""只读核对统一工程的 A/B 资产依赖；不保存地图或重新生成内容。"""
import unreal

registry = unreal.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = unreal.AssetRegistryDependencyOptions(
    include_hard_package_references=True, include_soft_package_references=True)
all_assets = registry.get_assets_by_path('/Game', recursive=True)
packages = {str(asset.package_name) for asset in all_assets}
missing = set()
for package in packages:
    if not package.startswith(('/Game/WaterMirrorTown/', '/Game/FirstPerson/')):
        continue
    for dependency in registry.get_dependencies(package, options):
        dependency = str(dependency)
        if dependency.startswith('/Game/') and dependency not in packages:
            missing.add((package, dependency))
assert not missing, sorted(missing)
controller = unreal.load_asset('/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController')
assert controller
dependencies = {str(x) for x in registry.get_dependencies(
    '/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController', options)}
assert '/Game/WaterMirrorTown/TemplateInput/IMC_Default' in dependencies
assert '/Game/Input/IMC_Default' not in dependencies
assert unreal.load_asset('/Game/Input/IMC_Default')
for name in ['BP_WaterMirror', 'BP_Checkpoint', 'BP_FallVolume',
             'BP_OfflineNPC', 'BP_Evidence', 'BP_JumpArea']:
    assert unreal.load_asset('/Game/WaterMirrorTown/Core/' + name), name
unreal.log('UNIFIED_PROJECT_REFERENCES_OK')
