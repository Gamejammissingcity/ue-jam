import json,hashlib
from pathlib import Path
R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/SoftLightingPilot';c=json.loads((O/'candidate.json').read_text());v=json.loads((O/'validation.json').read_text());p=json.loads((O/'performance-report.json').read_text());a,b=p['summary'];count=len(c['material_copies'])
lines=['# L3 柔和动画风格街角小样','',
'已制作独立街角对照场景。正式 L1/L2/L3 地图、原有材质与玩法代码均未修改。','',
'## 查看位置','',
'- 基准地图：`/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline`。',
'- 动画风格小样：`/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation`。',
'- 同机位修改前：[01_before_main.png](../../SourceArt/L3/SoftLightingPilot/01_before_main.png)。',
'- 同机位修改后：[03_after_main.png](../../SourceArt/L3/SoftLightingPilot/03_after_main.png)。',
'- 第二视角：[修改前](../../SourceArt/L3/SoftLightingPilot/02_before_wide.png)、[修改后](../../SourceArt/L3/SoftLightingPilot/04_after_wide.png)。','',
'## 已实现','',
'- 沿用记忆主街现有房屋、树木、草丛、石子、长凳、路灯、水镜和标识。两版保持 163 个复制外观物件、相同补底地块、2479 个实例及 4 个文字对象。',
'- 渐变天空穹顶替换黑色远景，采用浅蓝背景；未新增贴图，没有启用体积雾。',
'- 暖白主光 55000，色温 5600K，调整光向，让主要立面受光；天光强度 1.8，关闭黑色下半球。',
'- 主光阴影强度调整为 0.5，沿用稳定 PCF 过滤，抬高暗部、降低树下和地面投影的对比。没有采用噪点明显的 PCSS 版本。',
'- 房屋与木构使用独立 Default Lit 材质副本，保留源贴图和 Tint 参数，粗糙度 0.95、低高光；加入少量艺术化暗部保底亮度，让暖色主光与环境补光更协调。',
'- 手动曝光补偿 -13.5，饱和度 0.94，对比度 0.94，Bloom 0.2，环境遮蔽强度 0.3。',
'- 水镜、符文和灯芯沿用原有表现。无新增点光源、聚光灯或矩形灯；未启用 Lumen。',
f'- 本版建立 {count} 份局部材质实例副本，替换小样中的 {c["replaced_material_slots"]} 个材质槽；源材质文件未改写。','',
'## 开销比较','',
'RTX 4060 Laptop GPU；单编辑器离屏窗口 1920×1080、100% 渲染比例、固定主视角，120fps 上限。A/B/B/A 两轮，每次 300 帧，去掉前 30 帧。GPUTime 包含编辑器开销，不能视为打包游戏帧耗时或全关卡预算。','',
'| 版本 | GPU 中位数 ms | P95 ms | 绘制调用 |','|---|---:|---:|---:|',
f'| 基准 A | {a["gpu_ms"]:.3f} | {a["p95_ms"]:.3f} | {a["draw_calls"]:.0f} |',
f'| 柔和动画 B | {b["gpu_ms"]:.3f} | {b["p95_ms"]:.3f} | {b["draw_calls"]:.0f} |','',
f'本视角 GPU 增量约 **{b["increment_ms"]:.3f}ms（{b["increment_percent"]:.1f}%）**。两轮结果接近，但绘制调用由 {a["draw_calls"]:.0f} 增至 {b["draw_calls"]:.0f}，增长明显。虽然当前 GPU 增量较小，仍不应直接整场景推广。下一步需要拆分检查受光材质、阴影与天空的成本，控制投影范围及合批；此轮数据不能单独证明增加绘制调用的具体来源，也不能按比例推算整张 L3。','',
'## 验证与适用范围','',
'- 保存后重载两版，确认几何变换、实例数量、文字一致，贴图引用与 Tint 参数保持原值。',
'- 正式地图和源资产 SHA-256 与创建前一致；没有改碰撞或交互逻辑。',
'- 测试地图是灯光展示场景，未复制运行中的任务控制器，不作为可通关关卡。',
'- 未来接入正式 L3 时，需要同步适配现实/记忆两套光照配置；当前游戏代码会重设太阳亮度与饱和度，不能仅把小样灯光数值直接抄入地图。',
'- 当前为第一版视觉方向：阴影通过降低强度和环境补光显得柔和，并不等同于已经使用物理面积光软阴影；天空是简化渐变背景，云层与完整远景仍可后续完善。','',
'记录：`SourceArt/L3/SoftLightingPilot/candidate.json`、`validation.json`、`performance-report.json`；最终原始采样归档在 `SourceArt/L3/SoftLightingPilot/CSV/`。']
(R/'Docs/L3/柔和动画光照街角小样.md').write_text('\n'.join(lines),encoding='utf-8')
for f in ['campaign-hashes.json','source-asset-hashes.json']:assert all(hashlib.sha256(Path(path).read_bytes()).hexdigest()==h for path,h in json.loads((O/f).read_text()).items())
print(json.dumps(dict(material_copies=count,validated=True,gpu_increment_ms=b['increment_ms'],draw_call_increase=b['draw_calls']-a['draw_calls'],formal_maps_unchanged=True),ensure_ascii=False))
