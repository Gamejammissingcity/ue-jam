# 上传前验证

- 在仓库的 `Prototypes/WaterMirrorTown_L1` 独立路径运行 `Scripts/Project.ps1 -Action Build`，WaterMirrorTownEditor / Win64 / Development 构建成功。
- 使用 UE 5.8.4 / CL 58902052；构建工具返回成功。
- 副本 Content 和 Source 全文件 SHA-256 与当前工作工程一致。
- 配置分享清理：移除 Android 文件服务器访问令牌，关闭 Android 文件服务器及 Python 远程执行，未上传机器编辑器偏好。
- 仓库 `Scripts/CheckRepository.py` 通过：585 个 UE 文件使用 LFS（含原仓库资产）。
- `git lfs fsck` 通过。
- 原仓库已有二进制未修改；仅新增独立工程、说明和根 README 入口。
- 最新 L1 引擎流程测试见同目录 `L1_REALITY_GATE_TEST_RESULTS.txt`；完成界面见 `L1_Completed.png`。

未宣称 Windows 包已交付，也未宣称 L2/L3 或与根目录 JamGame 系统的合并已完成。本文件中的构建验证来自本机的新路径，异机验证由团队后续执行。
