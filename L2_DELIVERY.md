# 新版 L2 与统一工程整合

当前分支采用云端版 `L2_Apothecary` 地图及白盒。唯一工程入口已统一为根目录 `MissingWaterCity.uproject`；不再运行 Prototypes 下的旧工程。

- 新版路线、平台和材质保留；地图没有重新生成。
- main 的状态事件、机关进度查询、证据去重、医生确认对话、出口查询和三关切换迁入当前分支。
- 新增云端计时机关、符文进度、检查点世界及路线的磁盘快照。旧屋顶 L2 的中途存档不能套用新地图，原文件保留。
- 符文目标保留 Visibility 射线命中，但不阻挡 Pawn，解决原交付第 60 步通路卡住问题。

启动根目录 `OpenProject.cmd`。新版 L2 单关测试：`Scripts/PlayL2.ps1 -Test -Clean -EngineRoot <UE目录>`；正常三关串联及续玩测试见根目录 `Scripts/Project.ps1`。

输入：WASD、E、Space 二段跳/按住滑翔、Shift 冲刺、Q/左键记忆冲击、J 日志、Esc 暂停。医生后续对话通过 E/Enter/按钮确认，Esc/J 中断不完成任务。

原始交付和失败复测记录归档在 `Docs/L2Cloud/`。它们描述迁移前版本，当前整合结果以 `Docs/L2Cloud/整合验收.md` 为准。main 分支不会随本次交付分支提交自动更新。
