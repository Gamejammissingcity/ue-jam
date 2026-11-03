# L2 石子路与少量草丛
2026-11-02，参考用户提供的西式村庄路面截图，仅调整L2庭院Courtyard地面。
- 地面材质：/Game/Art/L2/Ground/M_L2_StoneRoad。
- 基础色与法线：Quaternius Medieval Village MegaKit免费Standard版T_UnevenBrick贴图。沿用资源包内CC0许可，不改写共享原贴图。
- 基础色调为低饱和冷灰色，粗糙度0.96，轻微高光。每个纹理重复单元覆盖320cm，使用原地面网格与碰撞。
- 边缘、墙脚共16处小草丛、32个草簇，无碰撞。草模型由脚本生成9片弯曲草叶，源码与OBJ保留在本目录。
- 未修改药铺木地板、井水、云端平台、原机关与节点。
- 保存前逐项核对368个原Actor的数值位置、旋转、缩放、网格与碰撞状态保持一致。报告：Artifacts/L2-ground-report.json。
- 生成与重应用：Scripts/BuildL2StoneGround.py。主接入脚本会优先保留本材质；本草丛使用独立标签L2GroundGrass。
- 备份：Artifacts/L2_before_stone_ground_20261102.umap。未提交或推送。
- 预览：Saved/Screenshots/WindowsEditor/L2Ground_Overview.png、L2Ground_Close.png，为编辑器视图；临时隐藏记忆云海以查看现实庭院，未保存隐藏状态。
