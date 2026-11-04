# L2 庭院与街区柔和衔接

执行脚本：Scripts/SoftenL2TownEdges.py。仅移除 L2TownExtension 下的 CourtyardStoneWall/CourtyardFence 外观，保留原 GardenBoundary 的隐藏碰撞及所有任务节点。四段弯曲石子路接向外围街道，边缘用间断草丛、土斑与碎石衔接，主路中线保持清楚。

直接复用 /Game/Art/Quaternius/Nature/Meshes 下的短草、圆石、岩块，以及 /Game/Art/L1/Materials/NatureCel 下的 Grass、PathRocks、Rocks、Ground_Soil 材质。没有修改 L1 共用网格或材质；新增道路网格在 /Game/Art/L2/SoftEdges。

本次为视觉开放，未扩大可游玩范围；原外围碰撞仍有效。新增装饰无碰撞。脚本按 L2SoftTownEdges 标签重建，可重复执行；如重跑 ExtendL2Town.py，最后依次执行 SoftenL2TownEdges.py 和 SyncL2SkyFromL1.py。

核对记录：Artifacts/L2-soft-edges-report.json。备份：Artifacts/L2_before_soft_edges.umap。预览为编辑器现实世界视图，未作为 PIE 通关验证。
