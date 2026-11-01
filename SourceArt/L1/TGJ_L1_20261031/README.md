# L1 美术资产接入准备

来源：d0u19-patch-1，提交 e2fb8c8，原包 TGJ L1.zip。原始文件保持原名，清单见 manifest.json。

当前保留两份 FBX、八张 PNG 和一张 JPG；本步尚未导入 UE、建立材质或替换灰盒。

已补齐：水车.fbx 引用的 wood.png，由用户单独提供，已放入 FBX 同目录。法线约定仍待核对。FBX 含来源机器绝对贴图路径，后续手动重新绑定。

测试地图：/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration。正式 L1_BrokenBridge 保持原样。测试图不加入正式打包地图列表；它复制原关卡内容，不是新的正式章节入口。

## 已确认的贴图部位

用户确认：shuiqu1normal.jpg 对应参考截图后方棕色的水渠围边/渠体，不是前方木制水闸。此确认仅确定部位，尚未确定图片是基础色、法线或其他数据，导入前检查图片内容后再绑定材质输入。参考图片为用户提供的图1.png。

用户确认为测试图片的 31nomal.001.png 已从本地接入资产删除，不参与后续导入。原 GitHub 压缩包未修改。

补充 wood.png：1024×1024，按水车木纹颜色贴图准备；后续在 UE 中重新绑定并核对效果，原 FBX 的绝对引用路径尚未改写。

## main 分支网格导入

已在 C:/Users/tiany/ue-gj 的 main 工作目录导入静态网格：/Game/Art/L1/Meshes/MainSet（18 个）、/Game/Art/L1/Meshes/WaterWheel（2 个）。关闭合并网格、自动材质/贴图导入和自动碰撞；尚未放入 L1 或替换灰盒。正式地图文件未修改。报告见 mesh-import-report.json。

待处理：主体部分网格有退化切线/接近零的副法线；水车缺少平滑组且部分切线接近零。后续材质与几何验收应检查 UV、法线及着色，不把本次导入视为最终美术验收。

最初的测试副本保留在隔离工作目录；本次已在 main 中从正式 L1 重新复制并接入美术测试地图。

## main 分支贴图与材质

已导入 9 张图片到 /Game/Art/L1/Textures，创建 2 个主材质及 9 个实例到 /Game/Art/L1/Materials，并绑定 20 个网格的材质槽。颜色对应由 FBX 的 Model→Material→DiffuseColor 连接确认，详见 fbx-material-mapping.json 和 material-import-report.json。水车使用补充 wood.png；两米参照物使用独立灰色参考材质。

水渠模型立方体.008 原 FBX 引用 textures/packed/31shuiqu，该基础色未交付且未嵌入 FBX；暂用 MI_L1_Canal_PendingBaseColor 的可调棕色，不是正式颜色贴图。

shuiqu1normal.jpg 对应水渠、shuizha_normal.png 对应水闸，均作为法线数据导入（sRGB 关闭、Normalmap 压缩），不是 Base Color。法线空间与绿色通道约定尚未确认，关联实例的 NormalTexture 已指定，但 NormalStrength 暂为 0；确认后再启用并检查原网格切线问题。未凭文件名自动翻转绿色通道。

当前没有交付粗糙度/金属度贴图：实例使用可调初始值 Roughness=0.75、Metallic=0，不作为正式效果定稿。尚未在关卡摆放或替换灰盒，也未提交推送。

## main 测试地图视觉替换与定位

当前测试地图：/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration，位于 C:/Users/tiany/ue-gj。

已摆放 20 个美术显示部件：房屋、三段桥板、小船组合、水闸框架/活动部件、控制器、水渠与水坑、水面反馈、水车支架和轮体。根据各组原始包围盒消除导出坐标偏移、重新确定尺寸和朝向；船与活动水闸附着到原运动对象，轮体围绕原轮轴中心旋转，支架固定。附着部件使用独立世界缩放，避免原机关非均匀缩放把模型压扁。

原灰盒对应显示组件隐藏，但玩法碰撞、交互 ID、触发范围、检查点、安全落点、运动标签和原 Actor 位置不变。美术显示部件均无碰撞，不另设第二套机关逻辑。未提供对应美术的地面、边界、护栏及交互标记仍保留灰盒显示，不宣称全场景美术替换完成。

完整桥体不强行压缩塞进旧通路，当前三段桥面先用木桥板接入，2m参照物不放入玩法。桥板已作仅视觉的 20 cm 抬升校准，使实际木板表面不被原岸面遮住；不改变通行碰撞。水渠基础色仍是临时棕色，两张法线未启用。水闸两个网格的固定/活动语义仍需美术人工确认。

验证：原 Actor 位置保留、船与活动水闸跟随原运动、水车转动不漂移已通过；测试地图 L1 实际全路线和 WMCoreSafety 通过 L1_STANDALONE_COMPLETE，结果无 FAIL，进程正常退出。路线证据 placement-runtime-tests.txt；定位及附着记录 placement-report.json、placement-audit.json。最终桥板微调只影响无碰撞显示高度。运行日志含安装环境 ToolsetRegistry 的 PythonTestRunner 启动错误，不作为本次美术资产错误，也不声称全日志零错误。

正式 L1_BrokenBridge、工程配置和源代码未改动。测试图未加入正式打包列表；未提交或推送。

## 视觉与玩法碰撞分离

仅改 main 中的 L1_ArtIntegration 测试地图。Outliner 分组：
- L1_ArtTest/01_Visual：20 个美术部件、保留的无碰撞交互标记，以及 8 个地面/边界/护栏灰盒显示副本。所有显示件 Actor 与网格组件均为 NoCollision，不生成重叠事件。
- L1_ArtTest/02_GameplayCollision：16 个原玩法碰撞代理，按 Static、WorldConditional、Moving 分类。保留原形状、位置、缩放、Pawn/Visibility 阻挡响应及 Boat/Gate/Wheel/Memory 等机制标签；关闭显示、阴影、主渲染/深度、反射捕捉、实时天空捕捉、光线追踪显示及距离场光照影响。
- L1_ArtTest/03_Interactions：10 个原交互逻辑节点，ID、位置及安全落点不变。
- L1_ArtTest/04_RetiredGrayboxVisuals：已经由美术替换的旧无碰撞外观，不参与碰撞。

8 个灰盒显示副本附着到各自碰撞所有者，但不复制机关驱动标签，避免重复移动；美术船、水闸、轮体仍附着到原运动对象。碰撞仍使用原灰盒包络，不声称已经自动贴合全部美术细节；后续调整碰撞必须单独回归玩法路线。

详细代理、显示件和响应清单见 visual-collision-separation.json。正式 L1、源代码与共享网格资产未修改，未提交推送。

分离后再次加载核对：10 个交互节点的 ID、位置、触发范围、安全落点与正式图完全一致；16 个碰撞代理不渲染且碰撞模式保留，显示件均无碰撞。L1 全流程及安全恢复通过 L1_STANDALONE_COMPLETE，结果无 FAIL，证据见 visual-collision-runtime-tests.txt。停用的旧无碰撞外观也已关闭残留渲染通道。

## 顺序验收结果

六项测试已执行，详见 Acceptance/顺序验收报告.md。基础检查和独立 L1 全路线通过；独立存档可恢复玩家/世界/机关数据，但继续游戏会加载正式灰盒 L1，因此美术测试地图续玩未通过。原本测试地图上的保存恢复不能据状态通过就视为美术场景通过。源码检查还发现重新开始固定进入正式 L1，该入口未单独点击复测。本次只测试、记录，没有修正路由或改动正式关卡与源码。

## 读档地图路由修复

上述顺序验收中的读档问题现已修复。新存档记录实际测试地图，跨进程读取、状态恢复及通关通过；旧存档保持原兼容规则，原文件未改写。重新开始地图选择亦已修正并通过自动化。此前‘源码未修改’等描述为对应阶段历史记录。详见 [修复验收](Acceptance/ResumeRoutingFix/修复验收.md)。未提交推送。
