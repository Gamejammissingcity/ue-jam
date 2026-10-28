# UE Jam 五人协作仓库

UE 5.8.4 协作仓库。当前以 A 交付的 `MissingWaterCity` C++ 灰盒工程为关卡接入基础，B 在其现有运行时接入公共接口，保留 A 的地图、路线和碰撞。当前接口见 [技美接入说明](Docs/技美接入一页纸.md)。根目录 `JamGame` 蓝图工程只保留为早期程序测试环境，历史范围见 [接口与验收](Docs/前三天接口与验收.md)。

5.8.4 的插件版本、验证结果与旧版恢复点见 [迁移记录](Docs/UE584迁移记录.md)。本机原 UE 5.7.4 独立保留。

正式接入目标：`Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。先在仓库根目录执行 `powershell -ExecutionPolicy Bypass -File .\Prototypes\WaterMirrorTown_L1\Scripts\Project.ps1 -Action Build -EngineRoot D:\UE\UE_5.8`，再用相同脚本执行 `-Action Open`。原 `Scripts/Project.ps1` 只用于根目录旧测试工程。不会修改 Windows 文件关联或其他项目的启动方式。

版本控制采用 **Anchorpoint + 现有 GitHub 仓库 + Git LFS 存储**；文件锁统一由 Anchorpoint 管理。接入与双人验收见 [Anchorpoint 工作流](Docs/Anchorpoint工作流.md)。本机已将现有仓库接入 Anchorpoint 的 `gamejam` 项目，状态查询与单人加锁/解锁通过；双人锁与 main 推送后保锁仍待队友共同验收。

仓库：https://github.com/Gamejammissingcity/ue-jam

## 从这里开始

按飞书分工：A 维护正式关卡的路径、平台与碰撞布局；B 只维护公共交互、水镜、角色/相机、状态、检查点及系统集成；C 维护机关、触发器和演出。正式接入目标为用户确认的 Wangqinyang 交付：`Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`，L1 地图为 `/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge`。

从 [A 的 L1 灰盒工程](Docs/L1白盒工程.md) 开始试玩。B 沿用该工程的角色、GameMode 和交互入口扩展公共接口，不导入根工程的第二套角色/任务系统。根目录 `JamGame.uproject` 和 `L_IntegrationLab` 保留为早期程序测试环境，不作为正式关卡入口。

大家统一使用 main，不再创建个人或任务分支，不要求 Issue/PR 审批。任务使用飞书追踪。

日常：**Pull → Lock → 编辑、自测 → Commit + Push → 确认成功 → Unlock**。

旧分支上的改动先提交留底，整合后再切 main。共享地图和蓝图一次一人编辑，禁止强推、覆盖他人工作或强制解锁。详见 [快速开始](Docs/新手协作教程.md) 和 [Anchorpoint 工作流](Docs/Anchorpoint工作流.md)。

## 根目录旧测试工程环境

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
