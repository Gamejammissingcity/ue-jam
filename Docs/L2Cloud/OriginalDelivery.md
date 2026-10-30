> 历史交付记录：原分支路径和测试结果保留作追溯；当前根工程整合状态见 [整合验收](整合验收.md)。

# 当前 L2 云端白盒交付（2026-10-28）

本分支 `delivery/l2-cloud-20261028` 保存本机当前可运行 L2，包括最新 12 处缺字方框修复。基于此前个人灰盒提交 `567a055`，不是最新统一工程 main 的替代版本。不要将本分支整体合并覆盖 main；公共功能兼容合并尚未执行。

工程入口：`Prototypes/WaterMirrorTown_L1/MissingWaterCity.uproject`。
地图：`/Game/WaterMirrorTown/Levels/L2/L2_Apothecary`。

先安装 UE 5.8.4 和 Visual Studio C++ 构建组件，拉取本分支及 Git LFS 资源。在工程目录执行（按本机调整引擎路径）：

```powershell
powershell -ExecutionPolicy Bypass -File Scripts/Project.ps1 -Action Build -EngineRoot D:/UE/UE_5.8
powershell -ExecutionPolicy Bypass -File Scripts/PlayL2.ps1 -EngineRoot D:/UE/UE_5.8
```

自动检查使用 `PlayL2.ps1 -Test`；加 `-Clean` 测试无故障路线，`-ProbeDash` 检查冲刺间隙。

操作：WASD 移动、鼠标视角、E 交互、Space 二段跳/按住滑翔、Shift 空中冲刺、Q 或鼠标左键记忆冲击、J 线索、Esc 暂停。

交付包含地图、9 个材质、L2 专用 C++、角色接入、确定性关卡生成脚本，以及实现与测试报告。保留原工程依赖及 L1/L3 地图，未上传缓存或本机敏感配置。

测试报告见工程目录 `L2_TEST_REPORT.md`。之前的运行测试针对本地工程；本次另检查交付副本的构建和路线。场景标牌采用英文避免字体缺字，中文 HUD 与对话保留。

main 已接入队友的存档、对话确认和公共接口。后续需逐项合并 WMGameplay 接入点、补充云端机关的存档恢复，再执行统一工程回归；不可直接用本分支 WMGameplay 文件覆盖 main。

## 2026-10-28 上传副本复测

在独立分支交付目录重新构建：成功（UE 5.8.4，存在原有浮点精度转换警告）。仓库检查及 Git LFS fsck 通过。

重新执行 `Scripts/PlayL2.ps1 -Test -Clean`：**未通过**，第 60 步跳跃超时。解谜已完成；实际位置 `(15800,5569.681,3528.664)`，目标 `(15800,5800,3530)`。完整记录见 `Docs/Validation/L2Cloud/L2_DELIVERY_RETEST.txt`。原因未定位，不将此前本地通过记录视为本次副本已通关。

本次仅上传当前版本，未改动平台或玩法以掩盖复测失败。main 未修改。该交付仍需修复/复测第 60 步及与统一工程公共功能做兼容合并。
