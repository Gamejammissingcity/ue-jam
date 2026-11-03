# L1 混合林丰富

2026-11-02。仅应用于 `/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration`。

根据参考图的针阔混交、高树框景、成片林带与通透路径，新增 **249 棵树、86 组林下植被**。使用本地 Quaternius 资产包，新增导入 Pine_1～5、TwistedTree_1～3，与现有 CommonTree_1～5 混用，共 13 种树形变体，不代表 13 个生物学树种。

- 松树 126 棵、扭曲阔叶树 53 棵、普通阔叶树 70 棵。
- 近景 41 棵、中景 135 棵、远景 73 棵。松树以较高的 10.5～19 米树形建立竖向轮廓，远景部分略放大；阔叶树建立团块和林冠。
- 新树使用独立三档明暗材质，主要为深绿、橄榄绿、冷绿，少量赭黄集中成组。保留此前绿色主体与红色小组配色，不覆盖旧树的材质。
- 树根周围补充蕨类、植物、灌木及高草。避开测试路线、NPC、水镜、机关及旅店区域；沿河保留中央视线走廊。
- 所有新增物体禁用碰撞。近处树木可投影，中远景关闭投影。没有进行专项帧率或显存基准测试。

新物体位于 `L1_ArtTest/20_MixedForest`；新材质位于 `/Game/Art/L1/Materials/MixedForest`；新增树模型和纹理沿用 `/Game/Art/Quaternius/Nature` 目录。

## 验证资料

- `report.json`：完整新增物体清单、模型与配色、分层数量、路线距离及生成种子 11022026。
- `original-actors.json` / `final-audit.json`：原有 1209 个物体的位置、旋转、缩放、网格、材质、标签、显示及碰撞状态均未变化。新增共 335 个无碰撞物体。
- `before_00`～`before_03` / `after_00`～`after_03`：同一编辑器机位的林木丰富前后对比；截图时只在内存临时切换新增物体的显示，不保存临时状态。
- `runtime_00`～`runtime_06` / `runtime-report.json`：正常 PIE 玩家视角、实际 M1 水镜交互，检查现实→回忆→现实的滤镜权重 0→1→0 与普通玩家存档未变。
- `route-report.json`：最终完整 L1 美术测试地图路线及 WMCoreSafety 扩展检查 **112 项通过、0 项失败**，L1_STANDALONE_COMPLETE、退出状态 0，使用独立测试存档 `__L1MixedForest_20261102`。此处没有重复正式地图或 L2/L3 测试。

正式 L1 SHA256 保持 `62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6`。启动地图、机关碰撞、天空、山谷地形、灯光和曝光均保留，未提交或推送。

作者脚本 `Scripts/EnrichL1Forest.py`，复查脚本 `Scripts/ReviewL1MixedForest.py`。`L1_ArtIntegration.before.umap` 是此次开始前的测试地图快照。新增物体均带 `L1MixedForest` 标签；回退可按该标签隐藏新增物体，保留之后其他场景改动，避免整图覆盖。
