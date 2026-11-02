# L1 山谷开口、背景河道与两层远山

2026-11-02。仅修改美术测试地图 `/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration`。

## 最终改动

- 降低南北外围的 22 个近景岩块和 6 个草坡，打开沿河谷方向的远眺缺口。保留东西两侧岩壁和原有植被框景。
- 隐藏保留 136 个旧背景物体，包括原环形远山、短河道分段及河尾封堵物，不删除原资源。
- 新增 14 个网格：南北两端的弯曲河道、连续河岸，以及两层、每层四段错开的山脊。河道从场景边界外 22.5 米接出，延伸至南北各约 400 米，转弯后隐入山脚。山脊中心距离约 550～640 米及 1.25～1.34 公里。
- 新增一块低于主河面和可玩地面的远景补底平面，连接河岸、山脚与远山之间的背景空隙。合计新增 15 个物体、约 2.14 万个三角形，全部无碰撞、关闭投影。
- 新背景水面使用独立的哑光青绿色材质；新河岸使用低频大色块草地。原有主河道材质、共享自然材质、天空、灯光和曝光不改动。

新资产位于 `/Game/Art/L1/Meshes/OpenValley` 与 `/Game/Art/L1/Materials/OpenValley`，物体归入 `L1_ArtTest/19_OpenValley`。

## 验证

- `route-report.json`：最终单独渲染运行，完整 L1 路线及 WMCoreSafety 扩展检查 **112 项通过、0 项失败**，L1_STANDALONE_COMPLETE，退出状态 0。测试存档隔离为 `__L1OpenValleyFinal_20261102`。首次并发 NullRHI 运行在鼠标输入探针处失败，最终单独运行已通过，保留日志以便追溯。
- `final-audit.json`：核对原有 1194 个物体的预期位置、旋转、缩放；所有原有物体的网格、材质、标签和碰撞保持原样。164 个物体仅作记录内的背景变更，其余 1030 个保持原状。新物体均禁用碰撞。
- `runtime-report.json`：最终 PIE 正常玩家相机的四个现实机位、两个回忆机位与返回现实检查；实际使用 M1 水镜，权重应分别为 0、1、0。检查普通玩家存档未被修改。
- `before_00`～`before_03` / `after_00`～`after_03`：同一编辑器机位的修改前后对比；`04_valley_overview` 为俯瞰检查机位，不是玩家路线。
- `runtime_00`～`runtime_06`：玩家运行画面。编辑器与玩家相机视野不同，不应跨两类截图做逐像素比较。

正式 L1 SHA256 保持 `62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6`；启动地图、正式地图和机关碰撞保留。此次重跑的是美术测试地图路线，没有重复正式地图或 L2/L3 回归。

## 复现与回退

1. `Scripts/GenerateL1OpenValley.py` 生成 OBJ 和网格清单。
2. `Scripts/OpenL1Valley.py` 首次应用背景改动；检测到已应用时会拒绝重复创建。
3. `Scripts/RefineL1ValleySurfaces.py` 应用最终背景水面、草地与补底平面。
4. `Scripts/CompareL1OpenValley.py` 仅在内存切换背景前后状态用于截图，不保存地图；加 `-L1ValleyCompareAndRuntime` 可接着运行 `Scripts/CaptureL1OpenValley.py`。

`report.json` 保留每个旧物体的修改前后状态，`inventory-before.json` 保留原场景清单；`L1_ArtIntegration.before.umap` 为本次开始前的测试地图快照。已有未提交资源完整保留。回退应逐项还原背景状态，并隐藏新增背景，避免覆盖此后其他改动。未提交或推送。
