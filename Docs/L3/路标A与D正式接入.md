# L3 路标采用 A＋D

已在 integration/l3-public-interfaces 的 L3_MemoryMaze 正式接入。

## 替换结果

|用途|资产|组数|
|---|---|---:|
|RouteIntel、WrongWay、TerraceGuide 方向牌|A：Quaternius Arrow Sign|3|
|其余普通说明牌、区域名称和节点标签|D：iPoly3D Wooden Sign 纯木牌版本|44|

三处方向牌原来还各有一组重复的通用牌板和立柱，本轮与箭头外观合并，所以最终为 3A＋44D，共 47 组，不是 50 组。

共隐藏 103 个旧牌板、立柱与箭头显示，保留原对象。新增 94 个无碰撞显示对象，牌面和立柱拆分适配原尺寸；4 个网格合计来自 A 的 120 三角形与 D 的 92 三角形，场景新增可见模型约 4408 三角形。D 已去除原模型附带的草、石，采用本轮确认的轻量版本。

统一复用 L3 已有的木色材质，并采用两个独立双面材质实例；未增加贴图。箭头保留原几何所表达的世界 +X 指向，未根据答案或路线规则重新选择方向。

资源目录：/Game/Art/L3/Signposts。

## 摆放与文字

牌面尺寸适配原有文字。全部 74 段 TextRender 文字内容保持一致，原生交互节点、触发范围、任务文字和碰撞未修改；档案室内已完成的木标牌保持原样。

47 根新立柱均与原有平台高度衔接。其中 4 块原来悬在平台外的区域名称牌仅调整显示位置：

- M2 MIRROR ALLEYS：移至邻近街道路面边缘。
- C0 CLOUD ENTRY：移至 C0_Entry 平台边缘。
- C1 STAIR A: EAST / NORTH：移至 C1_StableRoot 平台边缘。
- C2 STAIR B: UP / ACROSS：移至 C2_StableRoot 平台边缘。

这些移动仅涉及新牌面、新柱体及对应文字显示对象；玩法交互点位置未移动。其余原有对象的变换、网格、材质、标签、碰撞和交互属性均与接入前一致。

## 验证

- 原有 3746 个对象逐项核对；仅上述 4 个区域文字对象的显示位置按记录调整。
- 原有 74 段文字内容全部一致。
- 新增 94 个显示件全部无碰撞；103 个旧占位件网格持续隐藏。
- 47 根支柱底部与所选平台高度核对通过。
- 266 项 L3 机关安全检查通过，0 失败。
- L1、L2 地图未修改。本轮没有修改 C++、没有重跑完整路线或打包测试。
- 原图形界面预览与最后两张区域牌预览均未保存临时世界显隐。

## 文件与回退

清单：SourceArt/L3/SignpostApply/report.json。
读回：SourceArt/L3/SignpostApply/readback.json。
截图：FountainLever.png、RouteIntel.png、WrongWay.png、CP3.png、C0_CLOUD_ENTRY.png、M2_MIRROR_ALLEYS.png。
原文字内容：SourceArt/L3/SignpostApply/original-texts.json。

完整地图备份：Saved/Backups/L3_BeforeSignpostApply.umap。新增显示件带 L3_SignpostArt 标签。

资产来源沿用候选阶段已核对的具体模型 CC0 许可：

- A：[Quaternius Arrow Sign](https://poly.pizza/m/dwmvPHHCdq)。
- D：[iPoly3D Wooden Sign](https://poly.pizza/m/mxyDWLsKer)，仅去除 Herbs、Rocks 装饰并拆分原有木牌及柱体。

原文件、作者页面归档、哈希与派生记录保留在 SourceArt/L3/SignpostCandidates。
