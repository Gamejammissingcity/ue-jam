# L2 Quaternius 资产接入
基线：GitHub delivery/l2-cloud-20261028，8db629d3390e3ccf1c9187900e7737e085a81aa4（2026-11-02核对）。
来源：
- https://quaternius.com/packs/fantasypropsmegakit.html
- https://quaternius.itch.io/fantasy-props-megakit
- https://quaternius.com/packs/medievalvillagemegakit.html
- https://quaternius.itch.io/medieval-village-megakit

均为官方免费Standard版，未购买Pro/Source。许可原件在解压目录License_Standard.txt，ZIP校验值见download-sha256.json。
选用29个道具、17个建筑模型，导入/Game/Art/L2/Quaternius。实际文件与包围盒清单见项目Artifacts/L2-imported-assets.json。
使用基础色贴图、双面、哑光材质；未使用Source版自定义着色器，不宣称已实现完整动态三档明暗。
原关卡云端路线、节点ID与机关状态保留。药铺外壳、庭院陈设和阁楼接入资源包；包内无专用井和拉杆，井沿用砖件组合，拉杆使用木支架和简化活动杆。
运行Scripts/ImportL2Quaternius.py导入；Scripts/IntegrateL2Quaternius.py布局。运行布局前必须备份地图并取得Anchorpoint锁。
