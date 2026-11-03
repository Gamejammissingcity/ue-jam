# 草地颜色丰富度与层次

在现有三档明暗风格上调整草丛和地表的配色。仅修改材质资源，正式 L1 与 L1_ArtIntegration 地图文件字节保持不变；没有增加模型、贴图、草点或碰撞。

## 配色与分布

中绿作为基底，叠加偏黄绿的亮色、偏冷的深绿色和少量暖枯草色。地表与草叶共用世界坐标噪声：大区域约 650 cm，次级区域约 220 cm；颜色成片衔接，不按每一簇随机撒彩色噪点。枯草色只出现在少量次级区域。

草叶保留原来的三档明暗，并增加根部、中段、草尖的阶梯明度差，草根约降低 12%、草尖提高 7.5%，辅以很轻的草簇亮度差异。蕨类、三叶草等林下植物使用较低的配色变化强度；树冠和岩石不受此次草地专用材质改动影响。

草土与湿土的计算和参数沿用 NatureCelStyle；配色变化只作用于草色，避免泥土道路或湿土被染绿。

## 资源

- `/Game/Art/L1/Materials/NatureCel/M_L1_GroundLayered`
- `/Game/Art/L1/Materials/NatureCel/M_L1_GrassLayered`

现有 3 个地表实例和 `MI_Nature_Grass`、`MI_Nature_Leaves` 改用上述独立父材质，材质路径本身不变，所以 PCG 原有引用无需重建。原始父材质保留。

可调参数：GrassMain、GrassSun、GrassDeep、GrassDry、GrassMacroScale、GrassMesoScale、GrassVariation。当前普通草与地表变化强度为 0.65，林下植物为 0.50；详细值见 `report.json`。

## 验证

最终重新加载并拍摄的 5 张图均来自实际 PIE，与 NatureCelStyle 使用相同机位。最终截图进程无材质编译失败或 Python 错误，文件格式检查通过。修改前后两张地图文件的 SHA256 保持相同，草点、模型摆放与碰撞未变。

这是低影响纯显示调整，本轮未重跑通关、跨进程存读档或性能测试，也不把前一轮的通关计数当作本轮新测试。仍沿用方向明暗模拟，不增加动态阴影分档。

脚本 `Scripts/EnrichL1GrassPalette.py` 可在完整编辑器中执行。若先重新运行 `UnifyL1NatureCelStyle.py`，需要最后再运行本脚本恢复分层配色；本脚本会更新其专用父材质和配色参数，不用于保留后续手工参数微调。

改动未提交或推送。
