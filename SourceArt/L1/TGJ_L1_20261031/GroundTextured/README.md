# 地面样板贴图验收

现有三层混合材质加入Poly Haven草地/泥土基础色细节、粗糙度与低强度DirectX法线。样板范围与此前GroundSample相同，只改显示材质，不移动模型/碰撞/交互，不修改正式地图。

通过实际PIE运行5个机位截图，确认地表细节可见，草、土、湿土颜色过渡保留，未发现本轮材质编译错误。尚未人工签收重复图案、不同视角的法线方向与全部画面性能；未重跑完整通关。05为抬高观察机位，非正常玩家高度。未提交推送。

资产来源与哈希见SourceArt/PolyHaven/Ground；可调参数GrassTex、SoilTex、GrassNormal、SoilNormal、GrassRoughTex、SoilRoughTex、TextureTileSizeCm、TextureStrength、NormalStrength、RoughnessDetailStrength。
