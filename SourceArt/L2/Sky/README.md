# L2 青蓝手绘感天空

材质：/Game/Art/L2/Sky/M_L2_CyanPaintedSky。脚本：Scripts/StyleL2CyanSky.py。独立于 L1 原材质，使用无接缝球面程序噪声生成大块云团、暖白亮部与冷蓝灰底部，未使用外部位图贴图。HLSL 源码保存在本目录。

青蓝渐变顶部较浓、地平线淡蓝白；SkyLuminance=10000。远雾线性颜色(0.45,0.68,0.82)，密度0.004，起始35米，最大不透明度0.65。灯光与曝光保持原设置。

重新执行 SyncL2SkyFromL1.py 会恢复 L1 天空；若保留此 L2 版本，应最后执行 StyleL2CyanSky.py。备份 Artifacts/L2_before_cyan_sky.umap；验证报告 Artifacts/L2-cyan-sky-report.json。原2647个Actor变换和碰撞保持一致，L1材质哈希未改变。
最终云方向使用逐像素 CameraVectorWS，远雾截止距离2000米，避免雾作用于5公里天空球产生三角面接缝。

第二步最终版本：最后执行 Scripts/RefineL2Sky.py，使用8组近云与12组细薄远云，解析式组合轮廓替代随机噪声。暖白顶面、蓝灰底部、柔边与较大蓝天留白；无新增贴图。实际源码 RefinedPaintedSky.hlsl。修正负数坐标括号及云外遮罩初值，去除三角接缝与条纹。最终编辑器预览已检查，未改变光照、曝光、玩法及碰撞；L1原版材质保持一致。日志 Artifacts/l2-refined-sky.log 与 l2-refined-sky-preview.log。
