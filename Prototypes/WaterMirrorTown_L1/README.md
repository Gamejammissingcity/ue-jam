# 水镜小镇 · L1 可玩白盒工程

这是 L1 当前可玩版本的独立 UE 5.8.4 C++ 工程快照。仓库根目录的 `JamGame.uproject`、公共蓝图、地图和配置保持原样。本目录可独立打开，不能仅把地图复制到主工程：地图依赖 `WaterMirrorTown` C++ 模块。

## B 公共功能接入

用户已确认本目录为 Wangqinyang / A 的灰盒交付，后续以此地图为接入基础。B 沿用现有角色、输入、水镜与 Director，不导入第二套 GameMode，不重新生成地图。现有 `WMGameInstance` 已接入统一状态查询、变化/通关通知、检查点数据与磁盘存档接口，详见仓库 [当前接口说明](../../Docs/技美接入一页纸.md)。地图资产、路线、碰撞与开闸顺序保持原样。

当前实现的“现实开闸 + 远岸取证”与飞书仍有差异，交由 A 确认并同步，B 不擅改。`SaveProgress/LoadProgress` 是数据接口，尚未实现从磁盘继续游戏的完整场景恢复；现有菜单和 L1 独立试玩行为不变。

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
已修复出生镜头向地面的问题。水闸只能在现实操作，小船移动结果跨世界保留，未取线索不能完成。L1 已启用独立预览，通关后不进入 L2。

## 目录与验收边界

- `Source/WaterMirrorTown/`：角色、输入、相机、交互、水镜、状态管理及 UI。
- `Content/WaterMirrorTown/Levels/L1/`：当前工作关卡。
- `Content/WaterMirrorTown/Levels/L2/`、`L3/`：先前创建的原型，现已搁置；包含在工程快照中不代表当前交付验收。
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

## 上传整理

保留 Content、Source、必要 Config 与工程描述
所有 UE 二进制继承仓库的 Git LFS 规则。后续在此工程编辑已有二进制仍遵循仓库 Anchorpoint 锁约定。将玩法合入根目录主工程属于后续整合工作，需保留双方系统并单独验收。
