"""集中生成前三天新增的公共系统；所有脚本均保留已有资产。"""
import runpy
from pathlib import Path
import unreal
scripts = Path(unreal.Paths.project_dir()) / 'Scripts'
for filename in ['BuildQuestManager.py', 'BuildGameplayActors.py']:
    runpy.run_path(str(scripts / filename), run_name='__main__')
if not unreal.EditorAssetLibrary.does_asset_exist('/Game/Jam/Gameplay/L_IntegrationLab'):
    runpy.run_path(str(scripts / 'BuildIntegrationMap.py'), run_name='__main__')
runpy.run_path(str(scripts / 'BuildGameplayRuntimeTest.py'), run_name='__main__')
runpy.run_path(str(scripts / 'TestQuestManager.py'), run_name='__main__')
unreal.log('JAM_GAMEPLAY_BUILD_OK')
