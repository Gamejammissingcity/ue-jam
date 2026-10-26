# UE Jam 五人协作仓库

这是团队的协作起点。本地初始化分支已加入 UE 5.7.4 蓝图基础工程、启动测试图与程序沙盒；具体玩法尚未实现，初版策划允许变更。工程验收状态与下一批任务见 [框架与开工计划](Docs/框架与开工计划.md)。

打开工程：`powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Open`。入口为 `JamGame.uproject`，默认引擎路径 `D:\UE\UE_5.7`，可用 `-EngineRoot` 覆盖。脚本检查精确补丁版本，并把大型缓存放在项目盘。

## 从这里开始

1. 所有者先阅读 [邀请成员](Docs/新手协作教程.md#邀请另外四位成员所有者操作)。
2. 所有人阅读 [新手协作教程](Docs/新手协作教程.md)，完成文档练习 PR。
3. 主程审查基础工程，管线负责人检查 LFS、版本、插件和打包，主策验收，再允许并行编辑资产。
4. 完整规则见 [仓库落地操作手册](Docs/仓库落地操作手册.md)。

仓库：https://github.com/wqyorxyq/ue-jam

## 当前约定

- 一个 `main`，每个任务一个 `task/任务号-英文说明` 分支。
- 每个任务建 Issue，写清负责人、资产路径和验收条件。
- 不直接推 main；别人检查 PR 后由主策合并。2026-10-25 已实配 main 保护：要求 PR 和1个批准，新提交撤销旧批准，讨论须解决，管理员受约束，禁止强推和删除。
- `.uasset` / `.umap` 等二进制进入 LFS；编辑已有资产前先取得锁，PR 合并验证后再解锁。
- main 加入 UE 工程后应始终可启动；交付包记录提交 SHA，不上传缓存或打包产物。

## 环境登记（加入工程的 PR 必须填写）

|项目|值|
|---|---|
|UE 精确版本|5.7.4 / CL 51494982，禁止自动升级|
|工程文件|`JamGame.uproject`，蓝图优先|
|启动地图|`/Game/Jam/Maps/L_Bootstrap`；个人测试图 `/Game/Jam/Sandbox/Programmer/L_Programmer`|
|插件版本与安装说明|引擎自带 Enhanced Input、Python Editor Script、Editor Scripting Utilities 随 5.7.4；Borealis 3.16 候选版本编译因内存不足中止，暂未启用，见框架文档|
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
