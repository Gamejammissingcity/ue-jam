# 水车旁连续地形起伏

在 `/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration` 中，以独立生成的连续地形替换上一版 4 个球体土丘。旧土丘隐藏保留。Outliner：`L1_ArtTest/17_WaterwheelTerrain`。

## 生成了什么

新增一块静态地形模型 `/Game/Art/L1/Meshes/Terrain/SM_L1_WaterwheelTerrain`。源文件 `SM_L1_WaterwheelTerrain.obj` 为数学高度场生成的真实几何，14,250 个顶点、28,024 个三角形，网格间距约 20 cm，使用平滑法线。没有生成 AI 图片，没有新增贴图，也不需要 Quaternius Pro / Source。

局部宽缓草坡、弯曲路肩、树根土包和 2–5 cm 的小尺度起伏相互连接；最大高度约 68 cm，最大坡度约 31 度。范围 X430–2900、Y-2120–130 cm。边缘平滑回落，路线、机关和水渠附近保持约 0.6 cm 的薄显示层，原有地面与玩法碰撞保留。

79 个已有树石植物显示件及 1,854 簇草重新按同一个高度场贴合。沿用现有草／土／湿土材质与已有自然资产。

## 验证与限制

- 导入后重新导出模型，核对全部 84,072 个三角形顶点记录与目标高度场；最大误差小于 0.002 cm，见 `orientation-check.json`。
- 编辑器内核对 1,854 簇草实际生成实例的位置，均与新地表一致。
- 27 个玩法、出生点与碰撞代理的变换、碰撞状态及标签保持不变。
- 正式地图 SHA256 仍为 `62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6`。
- 四张画面来自实际 PIE。01、02 为与上一版相同机位；03 为俯瞰；04 为较低机位观察路肩。
- 本轮独立运行 L1 通关与安全恢复检查：112 PASS、0 FAIL，包含 `L1_STANDALONE_COMPLETE`。`runtime-tests.txt` 仅提取本次进程日志，避免累计历史计数；存档槽指定为 `__WaterwheelTerrain_20261101`。
- 地形使用独立的双面地面材质副本，避免开放地形面的单面裁剪造成缺面。最终截图日志无 Python 或材质编译错误。

新地形是无碰撞显示件。主要抬高道路两侧的装饰区域，不将其当作新增可攀爬或可行走地形；如果以后要让玩家走上这些高处，必须另做对应碰撞与移动验证。天空、全局光照与其他占位仍沿用现有场景。没有性能签收，未提交或推送。

## 重建

1. 普通 Python 运行 `Scripts/GenerateL1WaterwheelTerrain.py`，输出 OBJ 与源数据报告。
2. UE Python 运行 `Scripts/ImportL1WaterwheelTerrain.py`，导入地形。
3. 完整 UE 编辑器运行 `Scripts/ApplyL1WaterwheelTerrain.py`，重新贴合植物、生成草并保存测试地图。此步骤完成会退出编辑器。

先保存其他编辑工作，重导入时关闭其他占用该资源的 UE 进程。`decoration-baseline.json` 记录首次贴合前的位置，供重复应用时避免累加高度；不要随意删除。若重建 `BuildL1WaterwheelGarden.py` 或手动重摆植物，应先核对这些基准，再重新应用地形。
