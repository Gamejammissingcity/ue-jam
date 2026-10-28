# 水镜遗城 · 统一 UE 工程

**唯一工程入口：仓库根目录 `MissingWaterCity.uproject`。本机双击 `OpenProject.cmd`，使用 UE 5.8.4 打开同一个工程。**

队友 Wangqinyang 的灰盒与 B 公共功能已合并到本工程。默认打开 `/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge`，内容浏览器路径为“内容 → WaterMirrorTown → Levels → L1”。点击 Play 开始；WASD 移动、鼠标视角、E 交互、Space 跳跃、J 线索、Esc 暂停。暂停可保存，主菜单/暂停可读取继续。

不再打开 `Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。旧目录已迁出活动工程；原始文件、个人本地配置和缓存保存在本机 D 盘迁移备份中，历史版本也可从 Git 恢复。Windows 文件关联和其他工程的打开方式未修改。

## 团队获取

1. Anchorpoint 拉取 main，并下载 LFS 资源。
2. 安装 UE **5.8.4 / CL 58902052**、Visual Studio C++ 游戏开发组件及 Windows SDK；安装团队约定的 Anchorpoint UE 插件。
3. 第一次拉取或 C++ 有更新时，在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Build -EngineRoot D:\UE\UE_5.8
```

4. 双击根目录 `OpenProject.cmd`。引擎在其他路径时，可把引擎路径作为第一个参数传入。

## 内容和分工

- `Content/WaterMirrorTown/`：A 的关卡及 B 公共节点。L1 是当前工作地图，L2/L3 原样保留并继续搁置。
- `Source/WaterMirrorTown/`：已接入的角色、交互、水镜、状态、相机、检查点、对话及续玩功能；C++ 模块名保持不变，避免破坏资产引用。
- `Content/Jam/`：早期公共蓝图与程序测试图，保留在同一工程中，非默认正式关卡。
- `Content/FirstPerson/`、`Characters/`、`Input/` 等：依赖和模板资产。冲突的第一人称模板输入已移至 `WaterMirrorTown/TemplateInput/`，两份输入均保留。
- `Docs/L1/`：队友原有流程说明、修复报告和验收记录；接口见 [技美接入一页纸](Docs/技美接入一页纸.md)。

A 维护布局、平台、碰撞与路线；B 维护公共功能；C 维护机关和触发器。单工程合并不等于三关串联完成，不新增或改造 A 的关卡。

## 测试与打包

`Scripts/Project.ps1` 支持 `Build / Open / TestPublic / TestL1 / TestResume / PackageL1`。打包仅包含 L1，输出 `Releases/L1-Windows/Windows/WaterMirrorTown.exe`。向队友交付整个 Windows 文件夹。

打包后执行 `Scripts/TestPackagedL1.ps1 -Resume` 验证成品存档恢复及 L1 路线。测试记录、缓存和构建输出留在 D 盘，不提交 Git。

## 协作

GitHub： https://github.com/Gamejammissingcity/ue-jam

统一 main，Anchorpoint 管理锁、Git LFS 存储二进制。日常顺序：Pull → Lock → 编辑自测 → Commit + Push → 确认成功 → Unlock。已有共享资产一次一人编辑，不强制解锁或覆盖队友改动。任务仍以飞书分工为准。
