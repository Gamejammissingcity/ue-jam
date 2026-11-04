# L2 小镇外围与远山扩展
日期：2026-11-03。作用地图：/Game/WaterMirrorTown/Levels/L2/L2_Apothecary。

## 景观范围
- 外围新增28栋背景房屋、7段街道、两层共32段山脊，地景覆盖约1200米见方。
- 沿用Quaternius免费Standard版模块，新增少量窗框、栏杆、石墙。道路使用与庭院相同的石块贴图和世界坐标铺贴。
- 山脊为脚本生成的连续高度网格，源OBJ保存在SourceArt/L2/TownExtension，使用独立材质。
- 庭院边界保留原有碰撞，显示改为120cm石基座加180cm栏杆，可看到街区。新增外围均为无碰撞景观，没有扩大可行走的任务边界。
- 现有石子路、少量草丛、井水机关、云端路线、NPC与线索节点保留。

## L1 天空同步依据
已获取远程l1-additional-assets分支，基准提交dff78b5。
依据该分支FixL1SkyLighting.py和TuneL1WarmLighting.py，参考脚本副本随本目录保存。未合并分支，未修改L1地图。
L1美术版实际使用SkyAtmosphere，不是另加一层天空球贴片。L2采用相同大气方案与暖色光照：
- 主光24000 lux，方向pitch=-35/yaw=-35/roll=0，颜色(1,.82,.62)。
- 无阴影补光3000 lux，方向pitch=-45/yaw=145/roll=0。
- SkyLight使用Engine DaylightAmbientCubemap，强度0.65，暖白色。
- 雾密度0.0025，45米后起效；ISO100、1/125秒、f/8手动物理曝光，曝光补偿0，Bloom0.1。
- 未更改原有药铺室内补光灯。

## 一并修正的接入问题
先前脚本误用Rotator的位置参数：Rotator(0,90,0)实际是pitch=90而非yaw=90。
本轮统一使用明确的pitch/yaw/roll关键字，修正药铺部分墙体、陈设、草簇、背景建筑与山体的朝向，以及太阳/补光方向。
药铺构件的视觉与碰撞朝向因此得到纠正，不能将其表述为所有美术碰撞完全不变。103个原玩法Actor的坐标、状态配置和路线保持不变，另行执行完整L2通关复验。
变换核对按数值比较，不使用含对象地址的字符串。

## 维护与验证
运行顺序：ImportL2Quaternius.py（首次导入）→ IntegrateL2Quaternius.py → BuildL2StoneGround.py → ExtendL2Town.py。
重复执行Town脚本仅重建L2TownExtension标签下的景观和专用曝光、补光，不删除原任务节点。
后台记录：Artifacts/L2-town-extension-report.json、l2-town-extension.log、l2-orientation-fix.log、l2-ground-upright.log。
预览：Saved/Screenshots/WindowsEditor/L2Town_Overview.png、L2Town_Player.png、L2Town_Horizon.png。
预览临时隐藏Memory专属景观，表现现实庭院；隐藏状态不保存。截图为编辑器视图。
备份：Artifacts/L2_before_town_extension_20261103.umap。地图Anchorpoint锁由本机持有，未提交或推送。

## 本轮最终验证
- 旋转诊断确认位置参数Rotator(0,90,0)等价于pitch=90；最终构件与灯光已全部改用明确轴名。
- 药铺朝向纠正后103个玩法Actor位置保持一致；外围生成后363个受保护Actor的变换、网格与碰撞开关核对通过。
- 最终L2 Clean完整通关复验通过：L2_STANDALONE_COMPLETE；102.4秒，二段跳19次、冲刺6次、充电4次、弹簧4次。
- 最终预览已核对玩家高度、街区整体和屋顶/远山层次，属于编辑器视图；未将其当作PIE截图。
- 本轮没有再次执行跨进程续玩或打包，也未做性能专项签收。
## 最新 L1 天空复用（2026-11-03）
L2 直接引用 L1_ArtIntegration 中的 M_L1_PaintedSky，不另建天空材质副本。天空球位置、缩放，以及实际地图中的光照、曝光、远景雾均由 Scripts/SyncL2SkyFromL1.py 同步。天空球无碰撞、无阴影，现实与记忆世界共用。
重新执行 ExtendL2Town.py 后，最后执行 SyncL2SkyFromL1.py，以保留最新 L1 天空与雾色。同步报告：Artifacts/L2-latest-L1-sky-report.json。原有 1143 个非灯光物件变换、网格、碰撞核对通过，L1 源地图未修改。
## 主区域附近建筑加密
Scripts/DensifyL2Buildings.py 将近处 22 栋简单房屋替换为多立面细节建筑，另加 10 栋填充街巷，共 32 栋：阳台住宅、沿街商铺、窄高楼、石塔各 8 栋。保留更远的 6 栋背景楼。高度约 8.3–17.2 米，使用现有 Quaternius 墙体、瓦顶、门窗、阳台、支撑与藤蔓模块，新增建筑均为不可进入的无碰撞景观。
原玩法节点、天空和地面衔接保持原状；报告 Artifacts/L2-dense-buildings-report.json。原布局尺寸保存于 dense-building-layout.json；若重建外围场景，依次执行 ExtendL2Town.py、DensifyL2Buildings.py、SoftenL2TownEdges.py、SyncL2SkyFromL1.py。
