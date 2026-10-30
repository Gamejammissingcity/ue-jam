> 历史交付记录：原路径和测试结论保留作追溯；当前接口版本以 [接口与状态映射](接口与状态映射.md) 和 [接口验收记录](接口验收记录.md) 为准。

# L3 交接

打开 `MissingWaterCity.uproject`，加载 `/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze`，Play 开始。

操作：WASD、鼠标、E 交互、Space 二段跳/按住滑翔、Shift 空冲、Q/左键记忆冲击、J 证据、Esc 暂停。跳跃区域自动第三人称。

运行 `Scripts/PlayL3.ps1 -Test` 验证完整路线，`-Audit` 验证软锁，`-Chain` 从 L2 通关出口测试衔接。可用 `-EngineRoot` 指定 UE 5.8.4。

美术替换：橙色为屋顶/楼梯；浅蓝为云端固定或临时平台；青色为移动补给；紫色为可攻击晶体；绿色为已解锁永久路线；蓝色为水镜；金色为阅读、选择及终点。

保留碰撞尺寸和 Actor 类型，替换 `ReplaceableMesh` 与材质即可。楼梯显隐依赖 `StairGroup/Orientation`；绿色通路依赖 `RequiresFlag`，不要把两者混到同一个对象。

主策划可调：Director 的 WalkSpeed、GlideCapacity、DashSpeed、DashDuration、PulseRange；楼梯安全点 StairASafe/StairBSafe；各节点 SafePoint、ArrivalYaw、WorldFilter；Actor 位置、尺寸；临时平台 Lifetime；补给 Motion、Period、Size。调平台后要同步其视觉尺寸、路线测试落点及恢复点，重新跑测试。

修改前备份：`Backups/BeforeL3Rework_20261028_202310`。生成脚本会重建 L3；直接在编辑器调出的新数值应同步回脚本，避免下次生成覆盖。

## 城市与道具灰模补齐

新增灰模统一放在 `L3/Art`，覆盖城市场景、档案室、水镜、攻击机关、线索桌与路牌。详见 `L3_SETDRESS_REPORT.md`。独立运行 `Scripts/dress_l3_maze.py` 只重建装饰；完整生成脚本也会自动补齐。新增造型不参与碰撞，原玩法代理保留。
