# 文案落位说明

原表：CopySource.xlsx。BilingualCopy.json 保留 83 条非空原文和译文供团队参考，不代表全部显示。
Placement.json 为本次实际落位对照；Source/WaterMirrorTown/WMPlacedCopyData.inl 为中英文替换表。

- 首页现有便签：压缩开场背景。
- 目标条、暂停进度、笔记目标：共用阶段提示，替换开发编号和调试描述。
- 断桥现有路牌弹窗：背景观察 + 水镜和水闸指引。
- 老板、医生：现有问题按钮逐轮提问，每次只显示一个回答；E 结束，历史保留问答。
- 线索页和档案室：只保留实际取得的证据；清理此前误导入线索页的叙事长文。
- 结尾现有便签：使用 D56。
- 未有对应资产的鹦鹉羽毛/铜钟拾取文案，以及与当前西岸解谜答案冲突的钟楼路线，不新增 UI、不强行接入。

音乐采用 main 的 Content/Audio/Music 三首 SoundWave 和水镜音效，主菜单与结束页使用视频提取的 SW_MenuEnding 循环音乐，开始/继续游戏切回章节音乐，章节旅行沿用淡出。旧的重复音乐导入保存在工程外备份。
验证：UE 5.8.4 编译通过；WaterMirror.Copy.BilingualWorkbook 覆盖双语、逐轮问答、旧线索迁移和三关选曲；L1 在 DX11 模式跑通，日志确认 MenuEnding → L1 → MenuEnding。用户已确认主菜单音乐可听到。DX12 离屏测试出现引擎渲染断言，本机 PlayGame.cmd 使用已验证的 DX11；本次未重新打包整套游戏。
