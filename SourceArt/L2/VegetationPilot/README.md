# L2 局部缓坡与植被试做

范围仅为药铺入口两侧、左右近街坊之间及一段主街，未向全村扩展。

- 中心交互区保留现有高度；外围局部地形最大相对抬高约 52 cm。
- 局部 PCG 共 1240 个植被实例，含 4 棵树；连续草带、灌木、蕨类与少量花草组成路缘。
- 草木无碰撞，入口及街道中线避让；房屋内部、交互节点和近地云端节点设避让范围。
- 原任务节点、云端机关、Director 和 PlayerStart 的位置、旋转、缩放及 Actor 碰撞开关保存前后逐项一致。
- 重载后的实际运行世界检测：151 个坡面射线采样全部命中；中心区无新增坡面侵入，药铺门口身体和头部高度净空通过。相邻采样最大坡度约 18.42 度。
- 静态编辑器世界的射线检查不能替代运行时物理验证；正式验收入口使用 PIE 世界。
- 已查看药铺入口、主街与鸟瞰截图。截图为编辑器现实世界视图；人工行走手感仍可继续复核。

生成：Scripts/BuildL2VegetationPilot.py。
运行时碰撞验收：Scripts/VerifyL2VegetationPilot.py。
重载记录：SourceArt/L2/VegetationPilot/reload-check.json。
生成记录：SourceArt/L2/VegetationPilot/report.json。
局部坡面碰撞重建：Scripts/FixL2PilotCollision.py。
云端路线：Scripts/PlayL2.ps1 -Test -Clean；结果见 Saved/WaterMirrorBuild/L2_CLOUD_CLEAN_TEST.txt。
截图：Saved/Screenshots/WindowsEditor/L2Pilot_Entrance.png、L2Pilot_North.png、L2Pilot_South.png、L2Pilot_Street.png、L2Pilot_Overview.png。
原图备份：Artifacts/L2_before_vegetation_pilot.umap。