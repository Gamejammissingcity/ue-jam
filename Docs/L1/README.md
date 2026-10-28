> 本目录为迁移后的说明资料；唯一工程入口在仓库根目录。操作命令均在仓库根目录执行，最新入口见 [根目录说明](../../README.md)。

# 水镜小镇 · L1 可玩白盒工程

这是队友交付的 L1 灰盒说明，使用 UE 5.8.4。工程和源码现已合入根目录 MissingWaterCity.uproject，原有公共蓝图和测试地图同时保留，WaterMirrorTown C++ 模块名保持不变。

## B 公共功能接入

用户已确认这些关卡来自 Wangqinyang / A 的灰盒交付，后续以此地图为接入基础。B 沿用现有角色、输入、水镜与 Director，不导入第二套 GameMode，不重新生成地图。现有 `WMGameInstance` 已接入统一状态查询、变化/通关通知、检查点数据与磁盘存档接口，详见仓库 [当前接口说明](../技美接入一页纸.md)。地图资产、路线、碰撞与开闸顺序保持原样。

当前实现的“现实开闸 + 远岸取证”与飞书仍有差异，交由 A 确认并同步，B 不擅改。暂停菜单可保存进度，主菜单/暂停菜单可继续游戏，恢复 L1/L2/L3 的位置、世界、机关、视角与证据。下落或水镜切换期间不允许保存；旧版数据存档不兼容时保留原文件并提示重新开始。正常游戏 L1 通关后进入 L2，再进入 L3。

`Content/WaterMirrorTown/Core/` 保留六个可复用节点预设；没有改动 A 的任何地图。2026-10-28 用户解除 L2/L3 搁置，B 公共功能已接入原有三关。下文 L1 路线及旧测试记录仍作为局部维护参考。

## 获取与运行

本机已编译后可双击 `OpenProject.cmd`，明确使用 `D:\UE\UE_5.8` 打开本工程；不修改 Windows 文件关联或其他项目的启动方式。其他安装位置通过第一个参数传入，或使用下述 PowerShell 命令。

1. 在仓库根目录运行 `git lfs install` 和 `git lfs pull`，取得真实的 `.uasset` / `.umap` 文件。
2. 安装 **UE 5.8.4（CL 58902052）**、Visual Studio 的 C++ 游戏开发组件和 Windows SDK。
3. 在本目录执行（将引擎路径替换为本机路径）：

```powershell
powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Build -EngineRoot "D:\UE\UE_5.8"
powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Open -EngineRoot "D:\UE\UE_5.8"
```
工程入口是 `MissingWaterCity.uproject`。默认打开 `/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge`。点击 Play，再按 Enter 或点击“开始游戏”。鼠标转向，WASD 移动，E 交互，Space 跳跃，J 查看线索，Esc 暂停。

## 当前 L1 路线

进入记忆 → 到桥头发现完整桥与堵路小船 → M1 回现实 → 现实开闸放船 → M1 再入记忆 → 过桥 → M2 回现实 → E 收集远岸线索 → 紫色出口完成。
已修复出生镜头向地面的问题。水闸只能在现实操作，小船移动结果跨世界保留，未取线索不能完成。仅 `TestL1` 的专用独立测试在 L1 结束；正常游戏继续进入 L2。

## 目录与验收边界

- `Source/WaterMirrorTown/`：角色、输入、相机、交互、水镜、状态管理及 UI。
- `Content/WaterMirrorTown/Levels/L1/`：当前工作关卡。
- `Content/WaterMirrorTown/Levels/L2/`、`L3/`：A 的现有原型，用户已允许 B 接入并串联；布局和路线仍由 A 维护确认。
- `Content/Preserved/`：开发前未命名场景的保存副本。
- `L1_GAMEPLAY_FLOW.md`：最新玩法、状态与维护说明。
- `L1_FIX_REPORT.md`：先前视角修复记录；其中旧开闸顺序以最新玩法说明为准。
- `Docs/Validation/`：本次 L1 自动运行测试记录和完成界面截图，不包含个人机器的原始日志。

L1 已执行实际引擎运行测试：角色沿路线移动、操作机关、跨世界切换、收集线索并显示完成界面；包含鼠标轴输入和防跳步验证。

重跑自动测试（会在独立游戏进程中自动走 L1，结束后退出）：

```powershell
powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action TestL1 -EngineRoot "D:\UE\UE_5.8"
```

结果写入忽略的 `Saved/WaterMirrorBuild/`。测试不启动 L2/L3。`-game` 使用编辑器程序运行时，现有 ToolsetRegistry 插件可能报告 PythonTestRunner 缺失；此前未阻断玩法测试。没有声称该插件日志错误已修复。

同一脚本还支持 `TestPublic`（状态及证据去重、磁盘存档）、`TestResume`（两个独立进程保存/恢复）、`PackageL1`（Windows Development 包，仅烘焙 L1）。打包输出在 `Releases/L1-Windows/Windows/WaterMirrorTown.exe`，整个 Windows 文件夹一起交付；运行不需要安装 UE。输出和缓存不提交 Git。独立队友电脑验收仍需队友实际执行。

三关整体使用 `TestCampaign / TestCampaignResume / PackageCampaign`；后者输出 `Releases/Campaign-Windows/Windows/WaterMirrorTown.exe`。`Scripts/TestPackagedCampaign.ps1` 验证成品连续通关，增加 `-Resume -ResumeChapter 3` 验证退出程序后的 L3 续玩。

打包后执行 `powershell -ExecutionPolicy Bypass -File .\Scripts\TestPackagedL1.ps1 -Resume`，会直接运行成品程序，验证退出重启后的恢复、L1 通关和 B 异常恢复。每次使用独立的 `Saved/PackageValidation/` 目录，不触碰玩家存档；去掉 `-Resume` 则从头跑完整路线。

## 上传整理

保留 Content、Source、必要 Config 与工程描述
所有 UE 二进制继承仓库的 Git LFS 规则。后续在此工程编辑已有二进制仍遵循仓库 Anchorpoint 锁约定。当前正式接入目标就是本工程，当前根目录 MissingWaterCity 已统一接入，旧测试资产仅作历史参考。
