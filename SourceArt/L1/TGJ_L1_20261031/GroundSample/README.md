# 草地、泥土、湿土材质样板

测试图L1_ArtIntegration，仅EastBank的无碰撞显示副本使用新实例。材质世界坐标区域约X=250–2350、Y=-1800–100cm，边缘渐隐回原地面颜色；其余关卡尚未应用。

资源：/Game/Art/L1/Materials/Ground/M_L1_GrassSoilWet，实例MI_L1_GroundSample。可调参数：GrassColor、SoilColor、WetSoilColor、ExistingGroundColor、SampleMin/Max、WetBandWidth、PathHalfWidth以及三层Roughness。

三层基础色与粗糙度混合，低频程序色差打散大片纯色。路径及河岸/水渠距离遮罩由当前地图世界坐标计算，并非自动识别新地图或移动后的水体。没有新增图片或接入外部地表贴图；草粒、土粒、法线、细节贴图与顶点绘制未制作。当前边缘偏柔，需确认配色和分布后继续细化。

5个固定机位在PIE实际运行中截图，材质编译和运行日志没有本轮材质错误。05_地面混合样板.png为抬高观察位置，其余为对应场景视角。原26个机关/碰撞代理变换保留，正式地图SHA256不变。未重跑完整通关（仅显示材质改动），未提交或推送。
