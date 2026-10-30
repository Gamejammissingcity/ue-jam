# L3 独立交付分支

当前关卡与打开方式见 [L3_DELIVERY.md](L3_DELIVERY.md)。工程入口为 `Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。本分支保存当前本地 L3 快照，尚未合并最新 main 公共系统。

---

> 当前 L2 云端白盒请先阅读 [L2_DELIVERY.md](L2_DELIVERY.md)。本分支为独立快照，尚未合入统一工程 main。

# UE Jam 五人协作仓库

UE 5.8.4 蓝图工程，已具备统一 E 交互、水镜、区域镜头、任务条件、章节事件及存档接口。默认地图演示第一关的“水镜 → 拉杆 → 船到位 → 远岸 → 返回现实 → 出口”，仍是程序联调场景。前三天任务范围、技美接入方法与验收边界见 [接口与验收](Docs/前三天接口与验收.md)。

5.8.4 的插件版本、验证结果与旧版恢复点见 [迁移记录](Docs/UE584迁移记录.md)。本机原 UE 5.7.4 独立保留。

打开工程：`powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Open`。入口为 `JamGame.uproject`，默认引擎路径 `D:\UE\UE_5.8`，可用 `-EngineRoot` 覆盖。脚本检查精确补丁版本，并把大型缓存放在项目盘。

版本控制采用 **Anchorpoint + 现有 GitHub 仓库 + Git LFS 存储**；文件锁统一由 Anchorpoint 管理。接入与双人验收见 [Anchorpoint 工作流](Docs/Anchorpoint工作流.md)。本机已将现有仓库接入 Anchorpoint 的 `gamejam` 项目，状态查询与单人加锁/解锁通过；双人锁与 main 推送后保锁仍待队友共同验收。

仓库：https://github.com/Gamejammissingcity/ue-jam

## 从这里开始

当前 L1 可玩白盒的独立工程与启动方法见 [L1 白盒工程](Docs/L1白盒工程.md)，位于 `Prototypes/WaterMirrorTown_L1/`；不替换下述主工程。

大家统一使用 main，不再创建个人或任务分支，不要求 Issue/PR 审批。任务使用飞书追踪。

日常：**Pull → Lock → 编辑、自测 → Commit + Push → 确认成功 → Unlock**。

旧分支上的改动先提交留底，整合后再切 main。共享地图和蓝图一次一人编辑，禁止强推、覆盖他人工作或强制解锁。详见 [快速开始](Docs/新手协作教程.md) 和 [Anchorpoint 工作流](Docs/Anchorpoint工作流.md)。

## 工程环境

|项目|值|
|---|---|
|UE 精确版本|5.8.4 / CL 58902052，禁止自动升级|
|工程文件|`JamGame.uproject`，蓝图优先|
|启动地图|`/Game/Jam/Gameplay/L_IntegrationLab`；个人测试图 `/Game/Jam/Sandbox/Programmer/L_Programmer`|
|插件版本与安装说明|本机 Anchorpoint 1.38.0 + Fab UE 插件 v0.68；工程声明启用，队友需自行安装同版本插件。旧 GitSourceControl 禁用，Borealis 停用。其余内置插件随 UE 5.8.4|
|目标平台与打包步骤|暂定 Win64 Development；`Scripts/Project.ps1 -Action Package`，输出至忽略的 `Releases/`|
|最新可玩包与提交 SHA|首次打包后填写|

## 团队

|角色|负责|
|---|---|
|文案副策1|文案、说明、试玩反馈|
|主策副程1|拆任务、主地图整合、验收及合并|
|主程序1（蓝图引擎）|核心玩法、公共蓝图、UI逻辑|
|主程序2（管线渲染）|渲染、插件、LFS、打包|
|美术1|模型贴图动画及美术源文件|

成员 GitHub 用户名由所有者邀请后登记；没有预先发送邀请。
