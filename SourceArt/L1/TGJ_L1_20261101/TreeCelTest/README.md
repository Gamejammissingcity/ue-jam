# 树木两档／三档明暗与手绘色块测试

测试地图 `/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration`。仅水车旁新增示范区的 4 棵树应用此测试，周围原树保留原材质，便于在场景中比较。原木样例位于 Outliner `L1_ArtTest/18_TreeCelTest`。

## 对应用户参考的实现

- 独立指定 BrightColor、MiddleColor、DarkColor。3 棵树使用三档，1 棵使用两档；树干与树叶分别调色。
- 使用顶点世界法线与导入时记录的主方向光向量计算明暗，再以两个阈值切成色块，边缘仅保留很窄的抗锯齿过渡。
- 树叶法线混入树冠径向方向以保留体积，CanopyNormalBlend=0.45；叠加低频值噪声扰动分界，避免规则明暗切面。树冠阈值为 0.56 / 0.80，PaintBreakup=0.42，PaintScaleCm=110。
- 不规则手绘色块用世界坐标噪声与分档遮罩生成；原有贴图主要保留透明轮廓和少量绘制细节。树叶不改变几何或透明轮廓。
- 测试主材质采用 Unlit，通过 Emissive 输出人工配色并补偿相机曝光，因此没有 PBR 镜面高光。Roughness=0.98、Metallic=0、Specular=0 的参数作为配置保留，但 **Unlit 模式下这些 PBR 输入不参与最终着色**，不能将无反光效果归因于它们。
- 原木端面螺旋直接使用补充包的 `long wood.png` 绘制贴图，并叠加同一套分档与色块。没有生成新图片，不需要重新建模。

UE 主材质：`/Game/Art/L1/Materials/TreeCelTest/M_L1_CelPainted`。实例分别为 `MI_L1_Cel_Bark`、`MI_L1_Cel_Leaves_3Tone`、`MI_L1_Cel_Leaves_2Tone`、`MI_L1_Cel_LogSpiral`。

## 这版测试的边界

这是普通材质中的方向明暗模拟，不是 Eevee Shader to RGB 或引擎级卡通光照移植。主光方向记录在材质参数里，修改场景灯光朝向后须同步参数；多个灯光、环境遮蔽和收到的实时阴影没有参与分档。原树和原木仍可向地面投射几何阴影，但接收阴影与树冠自遮挡不等同于正常受光材质。关闭选中显示件的动态间接光照参与，避免曝光补偿输出作为场景光源。

参考技术边界：[Epic 着色模型说明](https://dev.epicgames.com/documentation/unreal-engine/shading-models-in-unreal-engine)、[Emissive 输入说明](https://dev.epicgames.com/documentation/unreal-engine/using-the-emissive-material-input-in-unreal-engine)。

## 验证与记录

- `report.json`：测试对象、档数、主光方向和范围。
- `material-baseline.json`：4 棵树替换前的材质路径。只覆盖 Actor 的材质，不修改共享原始树木网格或材质。
- 四张图均为实际 PIE 运行画面：三档树木、树冠色块、螺旋原木端面、两档树木。
- 制作过程中检查 27 个玩法、出生点及碰撞对象的变换、标签和碰撞状态保持相同；新增原木显示件为 NoCollision。
- 正式 L1 地图哈希保持不变。本轮只做材质编译、结构与运行画面检查，未重跑完整通关或跨进程存读档，未做性能签收。

脚本 `Scripts/TestL1TreeCelMaterials.py` 须在完整编辑器中运行，会重新创建测试材质图并保存测试地图；不要用于覆盖后续手工调整。重建水车示范区后需要重新应用此材质测试。改动尚未提交或推送。
