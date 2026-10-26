# Anchorpoint 工作流

项目采用 **Anchorpoint + GitHub + Git LFS 存储 + Anchorpoint 文件锁**。仓库仍是 `https://github.com/wqyorxyq/ue-jam`，本机工程仍在 `D:\gamejam`，已有提交和分支历史保留。

## 当前接入状态

2026-10-26 本机已安装 Anchorpoint **1.38.0**；UE 5.7 的 Fab 插件 **v0.68** 已安装，二进制 BuildId 与本机 UE 5.7.4 一致。工程声明启用 Anchorpoint、禁用旧 GitSourceControl。无需编译 Borealis 插件，旧构建脚本已移除，历史源码和日志仍保留在忽略的 Artifacts 中。

客户端已登录到 `Workspace of kiola`，并将现有 `D:\gamejam` 接入为 `gamejam` 项目。已确认远程仍为 `wqyorxyq/ue-jam`、分支仍为 `task/anchorpoint-workflow`，提交历史和未提交工作均保留。CLI status 成功返回；程序沙盒地图的加锁、查询锁持有人、解锁均成功，测试结束后锁列表为空。尚未进行双人互斥与任务分支 push 后保锁验收。

## 两种锁必须分开

LFS 继续存储 `.uasset`、`.umap`、美术源文件等大文件。资产锁由 Anchorpoint 元数据服务管理，不再运行 `git lfs lock/unlock`。Anchorpoint 官方明确不支持 Git LFS Locking，两者不能混用。普通 Git / Desktop 看不到 Anchorpoint 锁；程序可以用 Git 处理文本、分支和 PR，二进制编辑前必须通过 Anchorpoint 查看并取得锁。

本轮移除了 LFS `lockable` 属性，改成显式 `-lockable`，避免旧客户端只读规则与 Anchorpoint 冲突。切换前本机查询 GitHub LFS 锁列表为空，没有自动释放任何人的远程锁。每位成员更新后应在自己的仓库执行：

```powershell
git config --local 'lfs.https://github.com/wqyorxyq/ue-jam.git/info/lfs.locksverify' false
git check-attr filter lockable -- Content/Jam/Core/BP_JamGameMode.uasset
# 预期 filter: lfs，lockable: unset
```

这只切换本仓库的锁检查机制，不关闭 LFS 上传钩子，也不修改全局 Git 配置。旧克隆中若资产仍为只读，先确认没有任何旧锁和未交付工作，由负责人按实际文件解除旧只读状态，不批量修改其他项目。

## 接入已有本地工程

1. 本人完成 Anchorpoint 登录，选择团队使用的工作区。在 New Project 中选择已有本地 Git 仓库，指向 `D:\gamejam`。**不要初始化新 Git 仓库，也不要覆盖或重新克隆进这个非空目录。**
2. 确认远程地址与当前分支；本次迁移分支为 `task/anchorpoint-workflow`。保留已有未提交文件，不选择 Revert / Checkout 覆盖工作区。
3. 队友通过团队同一个 Anchorpoint 项目加入；只有加入 GitHub 仓库不等于加入 Anchorpoint 锁服务。成员邀请由所有者操作，本轮没有发送邀请或更改云端访问权限。
4. 在 Fab / Epic Launcher 给相同 UE 版本安装 Anchorpoint 插件。启动 `Scripts/Project.ps1 -Action Open` 会指定 `Anchorpoint` provider；也可在 UE Revision Control 选择 `Anchorpoint (Git)`。打开工程期间保持 Anchorpoint 中该项目处于打开状态。
5. 核对 `.ap/config.ini` 的任务分支保锁设置已被客户端读取，再做双人演练。如果当前客户端版本不支持该设置，先暂停并行资产编辑，确认兼容方案。

插件为本机引擎安装项，没有把引擎插件的 DLL 拷入仓库。其他机器缺少插件时应先通过 Fab 安装，不能把缺插件提示当成工程损坏。账号、登录凭据和个人缓存不提交；客户端生成的 `.approj` 保留在项目根目录，是否提交团队项目标识应先检查其内容，不能伪造项目 ID。

## 日常流程

```text
Issue 写验收 → 更新 main → task/任务号-说明 → Anchorpoint/UE Check Out
→ 编辑、自测、保存 → Anchorpoint Commit + Push → GitHub PR
→ 他人审查、合并 → main 验证 → Anchorpoint 手动 Unlock → 任务完成
```

已有二进制先签出再编辑，新资产先登记唯一路径。UE 集成启用时由 Check Out 管理锁，不依赖客户端“文件修改后自动锁定”。主地图和公共父蓝图仍由单一负责人协调；个人测试在 `Sandbox/<成员代号>`。

Anchorpoint 默认 push 后自动解锁。本项目在 `.ap/config.ini` 配置 `no_unlock_branches = task/*`，用于任务分支 push 后保锁，合并并验证后才手动解锁。**必须先实测该客户端版本确实保锁**。不要假定 GitHub PR 合并会替你自动释放 Anchorpoint 锁。

可在 Anchorpoint 中建分支、Commit 和 Push；PR 和审查继续在 GitHub 完成。普通 Git 命令用于文本和分支时，先确保 UE 已保存、没有待处理二进制改动。禁止混用两套客户端同时执行 pull/commit/push，不使用 force push 或自动清锁。

## CLI 只读自检

本机 CLI 位于 `C:\Users\LENOVO\AppData\Local\Anchorpoint\app-1.38.0\ap.exe`。版本升级后路径可能变化，可查官方 Roaming 目录下的 ap.exe 入口。CLI 需要已登录并接入的 Anchorpoint 项目；一直无输出不代表检查成功。

```powershell
& "$env:LOCALAPPDATA\Anchorpoint\app-1.38.0\ap.exe" --cwd D:\gamejam --apiVersion 1 --json status
& "$env:LOCALAPPDATA\Anchorpoint\app-1.38.0\ap.exe" --cwd D:\gamejam --apiVersion 1 --json lock list
```

## 本机接入验证

- [x] 现有仓库接入成功，未新建或覆盖 Git 历史。
- [x] 客户端和 CLI 显示正确任务分支与本地改动。
- [x] 对 `Content/Jam/Sandbox/Programmer/L_Programmer.umap` 成功创建锁并查询到当前持有人。
- [x] 只移除本次测试创建的锁，锁列表已恢复为空。

## 首次双人验收

- [ ] 两人使用同一工作区和项目，能互相看到身份与测试资产的锁。
- [ ] A 签出测试资产；B 能看到锁持有人，重复签出被阻止。
- [ ] A 在 `task/...` 分支提交并 push 后，锁仍在 A 名下。
- [ ] PR 合并并验证后 A 解锁；B 能签出接手。
- [ ] UE 内显示锁和过期状态，提交前能发现未保存资产。
- [ ] 断网时不假定已获得团队互斥锁；恢复在线并核对锁后才继续共享资产编辑。

## 依据

- [导入已有仓库](https://docs.anchorpoint.app/git/import/)
- [Anchorpoint 文件锁与 Git LFS Locking 的区别](https://docs.anchorpoint.app/git/file-locking/)
- [任务分支保锁配置](https://docs.anchorpoint.app/git/config/)
- [UE 插件安装和使用](https://docs.anchorpoint.app/integrations/unreal/)
- [CLI](https://docs.anchorpoint.app/api/cli/)
