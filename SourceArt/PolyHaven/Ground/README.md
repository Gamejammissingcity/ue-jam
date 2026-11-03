# 地表贴图来源

Powered by Poly Haven。资产Leafy Grass与Brown Mud 02，官网素材许可CC0 1.0，https://polyhaven.com/license 。通过官方公开API查询文件列表，直接下载官方1K基础色、粗糙度JPG和DirectX法线PNG共6张，下载时核对官方MD5；本地SHA256见provenance.json。未下载示例渲染图用于材质。

UE资源位于/Game/Art/L1/Textures/Ground，接入M_L1_GrassSoilWet和MI_L1_GroundSample。原始图片不改写；材质取基础色的明暗细节，以保持原暖绿/棕色配色，纹理强度0.55、法线0.22、粗糙度细节0.35，平铺150cm。湿土共用泥土贴图并降低亮度及粗糙度。可在实例调整贴图与参数。

本轮范围仍为测试地图水车旁三层地面样板，未扩展整关。使用世界XY平铺，不是坡面三平面投射；后续若扩展陡坡需要另行处理拉伸。
