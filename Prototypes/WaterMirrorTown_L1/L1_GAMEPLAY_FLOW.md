# L1 当前玩法流程

此文档替代 `L1_FIX_REPORT.md` 中旧的开闸顺序。L2、L3 继续搁置。

1. 现实：旧桥断裂，使用近岸 M1 进入记忆。
2. 记忆：走到桥头，发现完整旧桥和堵路小船，记录 `bL1BridgeObserved`。
3. 从 M1 返回现实，记录 `bL1ReturnedForGate`。
4. 现实：操作水车旁的水闸拉杆。水闸打开、水车转动、水流出现，小船沿固定路径驶向下游。
5. 小船移动完成后，再用 M1 进入记忆，记录 `bL1ReenteredMemory`，走过完整旧桥。
6. 记忆远岸：用 M2 回到现实。
7. 现实远岸：调查黄色记录点，按 E 收集“远岸渡口记录”。按 J 可查看线索。
8. 进入紫色出口，显示 L1 完成界面。

## 状态与约束

- 水闸、拉杆、水车和水流反馈属于现实世界。
- 小船作为共同道路障碍，在两种世界中共享移动结果；不会因为切换世界或再次按 E 回到起点。
- 现实桥面始终断裂，开闸不会修复现实桥梁。
- 到记忆桥头查看前不能开闸；在记忆中不能操作现实水闸。
- 只有成功返回现实远岸后，才能取得 L1 线索。
- 线索唯一加入日志，重复交互只重读文本。
- 出口检查观察旧桥、返回现实开闸、小船完成移动、再次进入记忆、到达远岸、M2 返回现实与线索收集全部条件。

## 维护入口

- 地图：`Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap`
- 共用玩法：`Source/WaterMirrorTown/WMGameplay.cpp`
- 本次地图更新脚本：`Scripts/update_l1_reality_gate.py`。仅在 L1 已打开、未运行 PIE 时执行。
- 本次修改前备份：`Backups/BeforeL1RealityGate/`
- 如从生成脚本重新创建三关，应打开 L1 后再次运行本次地图更新脚本，应用最新流程。

关键新增状态：`bL1BridgeObserved`、`bL1ReturnedForGate`、`bL1ReenteredMemory`、`bL1ClueCollected`。

## 回归验证

运行证据以 `Saved/WaterMirrorBuild/L1_REALITY_GATE_TEST_RESULTS.txt` 和 `l1-reality-gate-runtime.log` 为准。测试使用真实 CharacterMovement 和碰撞行走，并通过共用交互入口执行水镜、拉杆和线索交互。

本轮结果：PASS。完成新路线并出现 `L1_STANDALONE_COMPLETE`；提前开闸、记忆中开闸、未取线索提前通关均被拒绝。重复拉杆交互和跨世界切换未重置小船位置，线索只加入日志一次。保留了水平出生、MouseX/MouseY 输入和返回第一人称的回归检查。上述检查为引擎运行自动测试，不代表新增的真人完整试玩验收。
