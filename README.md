# 水镜遗城 · 统一 UE 工程

当前 L3 交付分支保留新版迷宫与灰模，接入新版 L2 的公共状态、通关和续玩系统；唯一入口为根目录工程。详见 [记忆迷径公共接口整合](L3_DELIVERY.md) 和 [三关功能联调](Docs/Integration/三关功能联调.md)。

**唯一工程入口：仓库根目录 `MissingWaterCity.uproject`。本机双击 `OpenProject.cmd`，使用 UE 5.8.4 打开同一个工程。**

队友 Wangqinyang 的灰盒与 B 公共功能已合并到本工程。默认打开 `/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge`，内容浏览器路径为“内容 → WaterMirrorTown → Levels → L1”。点击 Play 开始；WASD 移动、鼠标视角、E 交互、Space 跳跃、J 线索、Esc 暂停。暂停可保存，主菜单/暂停可读取继续。

不再打开 `Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。旧目录已迁出活动工程；原始文件、个人本地配置和缓存保存在本机 D 盘迁移备份中，历史版本也可从 Git 恢复。Windows 文件关联和其他工程的打开方式未修改。

## 团队获取

1. 本次交付在 `delivery/l3-memory-maze-20261029`：Anchorpoint 切换该分支、拉取并下载 LFS 资源；尚未合入 main。
2. 安装 UE **5.8.4 / CL 58902052**、Visual Studio C++ 游戏开发组件及 Windows SDK；安装团队约定的 Anchorpoint UE 插件。
3. 第一次拉取或 C++ 有更新时，在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\Scripts\Project.ps1 -Action Build -EngineRoot D:\UE\UE_5.8
```

4. 双击根目录 `OpenProject.cmd`。引擎在其他路径时，可把引擎路径作为第一个参数传入。

## 内容和分工

- `Content/WaterMirrorTown/`：A 的关卡及 B 公共节点。正常新游戏按 `L1_BrokenBridge → L2_Apothecary → L3_MemoryMaze` 推进；三张地图的名称、布局和路线保持原样。
- `Source/WaterMirrorTown/`：已接入的角色、交互、水镜、状态、相机、检查点、对话及续玩功能；C++ 模块名保持不变，避免破坏资产引用。
- `Content/Jam/`：早期公共蓝图与程序测试图，保留在同一工程中，非默认正式关卡。
- `Content/FirstPerson/`、`Characters/`、`Input/` 等：依赖和模板资产。冲突的第一人称模板输入已移至 `WaterMirrorTown/TemplateInput/`，两份输入均保留。
- `Docs/L1/`：队友原有流程说明、修复报告和验收记录；接口见 [技美接入一页纸](Docs/技美接入一页纸.md)。

A 维护布局、平台、碰撞与路线；B 维护公共功能；C 维护机关和触发器。用户已解除 L2/L3 搁置，B 将公共系统接入现有三关；这不代表 A 的原型设计、C 的正式机关和 D/E 的内容已最终验收。当前进度见 [B 任务对照](Docs/前三天接口与验收.md)。

正常探索使用第一人称，L2/L3 跳跃区自动切第三人称，复用已有模板角色和动画。抵达新章节时自动保存；暂停菜单可手动保存，重新启动后可继续 L1/L2/L3。老板和医生使用已有离线台词；未配置正式话题时提供“查看当前目标/已获得线索”。取得线索会显示证据卡并加入 J 线索日志。

## 测试与打包

`Scripts/Project.ps1` 支持 `Build / Open / TestPublic / TestL1 / TestResume / TestCampaign / TestCampaignResume / PackageL1 / PackageCampaign`。`Package` 默认等同于 `PackageCampaign`。三关完整包输出 `Releases/Campaign-Windows/Windows/WaterMirrorTown.exe`；向队友交付整个 Windows 文件夹或对应压缩包，运行无需安装 UE。

打包后执行 `Scripts/TestPackagedCampaign.ps1` 从新游戏连续走到 L3 结尾；增加 `-Resume -ResumeChapter 3` 验证两个独立进程的续玩。编辑器运行时可用 `TestCampaignResume -ResumeChapter 2` 验证 L2 续玩。`TestL1/TestResume/PackageL1` 保留为 L1 局部测试入口。测试使用隔离存档，记录、缓存和构建输出留在项目所在磁盘，不提交 Git。另一台电脑的兼容性和人工手感仍需队友实际验收。

## 协作

GitHub： https://github.com/Gamejammissingcity/ue-jam

统一 main，Anchorpoint 管理锁、Git LFS 存储二进制。日常顺序：Pull → Lock → 编辑自测 → Commit + Push → 确认成功 → Unlock。已有共享资产一次一人编辑，不强制解锁或覆盖队友改动。任务仍以飞书分工为准。
