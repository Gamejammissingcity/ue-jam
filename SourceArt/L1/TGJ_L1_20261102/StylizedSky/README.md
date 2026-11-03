# L1 浅蓝手绘天空

2026-11-02。仅应用于 `/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration`。

新增 `/Game/Art/L1/Materials/StylizedSky/M_L1_PaintedSky` 与 `L1_PaintedSky`：浅蓝天顶、浅青蓝中段、暖白地平线，搭配静态稀疏低频程序云纹。云纹是本项目程序化近似，不是参考图片的原始云贴图。材质为 Unlit / Is Sky / 双面，球体关闭投影与碰撞，不带现实或回忆限定标签。

天空使用场景现有物理曝光，`SkyLuminance=8000`；色值为线性输出，经过当前曝光和色调映射后呈现，不能直接拿色卡数值当最终屏幕像素。保留原 SkyAtmosphere、太阳、补光、指定 Cubemap 环境光与后处理。远景雾颜色由线性 RGB 0.28/0.25/0.20 改为 0.68/0.70/0.64，雾密度 0.0025、开始距离 4500 cm 保留。

保存前对 1193 个原有物体逐一比较位置旋转缩放、网格、标签和碰撞状态，无意外变化。正式 L1 SHA256 仍为 `62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6`，DefaultEngine.ini 校验值未变。

验证资料：

- `00_before_editor.png` / `01_after_editor.png`：同一编辑器机位、分辨率的天空修改前后对比，关闭大气调试叠图。
- `02_reality_runtime.png` / `03_memory_runtime.png` / `04_return_reality_runtime.png`：正常 PIE 玩家相机固定视角，实际调用 M1 水镜交互。相机视野与编辑器不完全相同，不能把编辑器截图与运行截图当作逐像素对比。
- `report.json`：保存范围、地图保护与运行相机滤镜权重记录。
- `route-report.json`：本次美术测试地图的 L1 完整路线结果；78 项通过、0 项失败，包含 L1_STANDALONE_COMPLETE，退出状态 0。本次未加 WMCoreSafety，因此不是此前 112 项的扩展安全回归，也未重跑正式地图路线。

作者脚本：`Scripts/StyleL1Sky.py`。`-L1SkyCaptureOnly` 仅加载地图进行运行截图，不保存地图。不要对已应用天空的地图重复执行作者模式以免生成重复天空。未提交或推送。
