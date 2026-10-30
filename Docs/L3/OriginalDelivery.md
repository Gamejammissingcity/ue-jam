> 历史交付记录：原路径和测试结论保留作追溯；当前接口版本以 [接口与状态映射](接口与状态映射.md) 和 [接口验收记录](接口验收记录.md) 为准。

# L3 记忆迷径：当前本地工程交付

分支：`delivery/l3-memory-maze-20261029`。本分支交付当前本地 L3 三层迷宫、机关逻辑和城市/档案室/交互灰模，基于对应本地工程的旧 L2 快照 `40d7ebf`。

**这是独立可运行的本地快照，不是最新统一工程 main 或最新 L2 整合分支的替代版本。** 未覆盖这两个远端分支，尚未合入它们新增的公共存档与对话系统；不要整体合并覆盖队友代码。后续接入统一工程需逐项移植 L3 及其小量公共接入点，并重新测试。

## 打开正确工程

工程：`Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。

关卡：`/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze`。

需要 UE 5.8.4、Visual Studio C++ 构建组件及 Git LFS。拉取 LFS 文件后，在上述工程目录运行（引擎路径按本机调整）：

```powershell
./Scripts/Project.ps1 -Action Build -EngineRoot D:/UE/UE_5.8
./Scripts/PlayL3.ps1 -EngineRoot D:/UE/UE_5.8
```

输入：WASD、鼠标视角、E 交互、Space 二段跳/按住滑翔、Shift 空冲、Q/左键冲击、J 证据。地图已保存灰模，不需要先跑生成脚本。

## 内容

- 现实街区、记忆小镇、记忆云端三分区及 M5–M10 水镜网络。
- 双楼梯重构、三封印、双锚点、永久回救路径、档案室推理、CP1–CP8。
- 50 栋城市场景建筑、1,069 个新增灰模构件，以及全部交互点的实体造型。
- 关卡生成/灰模补齐脚本、实现/测试/交接文档与实景截图。

报告位于工程目录：`L3_IMPLEMENTATION_REPORT.md`、`L3_TEST_REPORT.md`、`L3_SETDRESS_REPORT.md`、`L3_HANDOFF.md`。美术替换分组在 Outliner `L3/Art`；新增装饰模型不承担玩法碰撞，保持原有机关和平台碰撞。

正常地图入口和角色控制保持不变。自动测试 `PlayL3.ps1 -Test` / `-Audit` / `-Chain`；Chain 使用 L2 出口状态夹具，不能当作完整 L2 通关测试。人工首玩时长及发行打包未验证。

不上传生成缓存、编译产物、备份或本机敏感配置；使用已有交付分支的脱敏配置。
