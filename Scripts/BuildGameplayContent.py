"""仅生成 B 负责的公共系统，保留已有资产；不创建地图或改变 A 的灰盒。"""
import runpy
from pathlib import Path
import unreal
scripts = Path(unreal.Paths.project_dir()) / 'Scripts'
for filename in ['BuildQuestManager.py', 'BuildGameplayActors.py']:
    runpy.run_path(str(scripts / filename), run_name='__main__')
# 地图与自动测试夹具由各自脚本显式管理，不随公共系统生成。
runpy.run_path(str(scripts / 'TestQuestManager.py'), run_name='__main__')
unreal.log('JAM_GAMEPLAY_BUILD_OK')
