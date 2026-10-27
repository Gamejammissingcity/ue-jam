# L1 视角与运行修复

本轮仅处理 L1。L2 / L3 资产保留，暂停开发和打包；L1 通关后停在本关完成界面。

## 原因与修改

- 实际读取发现 PlayerStart 的 Pitch 为 -90、Yaw 为 0。生成脚本误用了 Python Rotator 的位置参数。改为显式 `pitch=0, yaw=-90, roll=0`，并已保存 L1 地图。
- 角色被控制及开始游戏时重置俯仰/翻滚为 0，防止继承错误的出生角度。
- MouseX / MouseY 改用 Enhanced Input 动作绑定，移除旧的低灵敏度鼠标轮询。
- 关闭菜单后明确切回 GameOnly 输入、恢复视口焦点并清除忽略视角/移动标记；HUD 根容器不再参与自身鼠标命中测试。
- 增大菜单按钮字号和点击区域。
- L1 Director 的 Standalone Preview 已开启；出口显示 L1 完成界面，不切换 L2。

## 验证

编辑器模块重新构建成功。以实际引擎运行 L1，使用引擎模拟 MouseX / MouseY 输入，检查控制器旋转变化；随后以 CharacterMovement 移动角色，通过实际碰撞和正常交互走完 L1。

| 验收项 | 结果 |
|---|---|
| 出生朝向水平，Pitch 为 0 | PASS |
| MouseX 经 Enhanced Input 改变 Yaw | PASS |
| MouseY 经 Enhanced Input 改变 Pitch | PASS |
| 菜单关闭后隐藏鼠标、恢复视角输入 | PASS |
| 现实桥梁缺口无可站立桥面；记忆桥面有碰撞 | PASS |
| 记忆中小船实际阻挡桥头 | PASS |
| M1 切换、开闸、小船移动、角色过桥 | PASS |
| M2 返回现实，恢复第一人称 | PASS |
| 水镜重复输入被锁定 | PASS |
| 世界可见性和碰撞同步 | PASS |
| 缺少前置状态时拒绝通关 | PASS |
| L1 独立完成界面 | PASS |

证据：`Saved/WaterMirrorBuild/L1_FINAL_TEST_RESULTS.txt`、`l1-camera-runtime-final.log`、`FinalScreen.png`。当前编辑器 PIE 也读回了 Pitch=0、Yaw=-90。

验证边界：鼠标轴经过引擎输入事件自动注入验证，不等同于真人操作实体鼠标；桌面操作工具本轮不可用。编辑器以 `-game` 运行时，既有 ToolsetRegistry 插件会报告 PythonTestRunner 不存在，未阻断 L1 玩法测试；没有因此声称日志完全无错误。本轮未交付 Windows 独立包。

## 运行

打开 `Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap`，点击 Play，再点击“开始游戏”或按 Enter。
鼠标控制视角，WASD 移动，E 交互，Esc 暂停。PIE 若使用 Shift+F1 释放了鼠标，点击游戏视口重新捕获。

## 修改文件

- `Source/WaterMirrorTown/WMGameplay.h`
- `Source/WaterMirrorTown/WMGameplay.cpp`
- `Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap`
- `Scripts/build_water_mirror.py`（修正出生旋转参数，未重新生成 L2/L3）
- `Scripts/fix_l1_camera.py`（L1 修复脚本）

原始项目备份位于 `Backups/BeforeWaterMirror`；先前未命名场景已保存在 `Content/Preserved/OriginalUntitled.umap`。
