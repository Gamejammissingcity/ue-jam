import csv,json,statistics,shutil,hashlib
from pathlib import Path
ROOT=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');OUT=ROOT/'SourceArt/L3/FountainPrototype'
run=json.loads((OUT/'benchmark-run.json').read_text());dest=OUT/'BenchmarkCSV';dest.mkdir(exist_ok=True);rows=[]
for c in run['cases']:
 p=Path(c['path']);raw=list(csv.reader(p.open(encoding='utf-8-sig')));h=raw[0];data=[]
 for row in raw[1:]:
  try:
   d={k:float(row[h.index(k)]) for k in ['GPUTime','RHI/DrawCalls','DrawCall/Basepass']}
   if d['GPUTime']>0:data.append(d)
  except (ValueError,IndexError):pass
 assert len(data)==300,(p,len(data))
 data=data[30:];assert sum(d['DrawCall/Basepass']>0 for d in data)/len(data)>.95
 vals=sorted(d['GPUTime'] for d in data);rows.append(dict(mode=c['mode'],count=c['count'],round=c['round'],gpu_ms=statistics.median(vals),p95_ms=vals[int(len(vals)*.95)],draw_calls=statistics.median(d['RHI/DrawCalls'] for d in data)))
 shutil.copy2(p,dest/p.name)
summary=[]
for n in [1,4]:
 for mode in ['Base','Lite','Plus']:
  group=[r for r in rows if r['count']==n and r['mode']==mode];assert len(group)==2
  summary.append(dict(count=n,mode=mode,gpu_ms=statistics.median(r['gpu_ms'] for r in group),draw_calls=statistics.median(r['draw_calls'] for r in group),round_medians=[r['gpu_ms'] for r in group]))
for s in summary:s['increment_ms']=s['gpu_ms']-next(r for r in summary if r['count']==s['count'] and r['mode']=='Base')['gpu_ms']
protected=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
report=dict(summary=summary,runs=rows,campaign_maps_unchanged=True,hardware='RTX 4060 Laptop GPU, driver 592.82',context=run['context'],frames_per_capture=300,discarded_frames=30,rounds=2)
(OUT/'performance-report.json').write_text(json.dumps(report,indent=2))
lines=['# L3 喷泉、落水与水纹小样','',
'测试地图：/Game/WaterMirrorTown/Levels/Tests/L3_Fountain_AB。',
'素材目录：/Game/Art/L3/FountainPrototype。本阶段为独立技术美术小样；喷泉石构是尺寸代理，尚未接入正式 L3 或替代最终 G01 模型。','',
'## 已实现','',
'- 顶部 4 股弧形喷流、两层各 8 股落水，采用固定网格与滚动水纹。',
'- 每个落点 3 相位扩散环纹；增强版增加固定网格水花。',
'- 底池水位 20→90cm，落水末端与池面涟漪随 70cm 高度变化。截图覆盖 0%、50%、100% 以及关闭状态。',
'- 可控参数支持定格和关闭；现有玩法、碰撞、证据和交互代码没有修改。测试截图尚不能代替暂停/读档的运行时联调。','',
'## 成本对比','',
'RTX 4060 Laptop，单编辑器，1920×1080 窗口，100% 渲染比例，120fps 上限，固定镜头；每项 300 帧，去掉前 30 帧，两轮反序。包含编辑器界面，不能视为正式打包游戏的耗时。','',
'|数量|版本|GPU 中位数 ms|相对静态 ms|绘制调用|','|---:|---|---:|---:|---:|']
names={'Base':'静态池面','Lite':'喷流＋落水＋涟漪','Plus':'基础效果＋水花'}
for s in summary:lines.append('|%d|%s|%.3f|%+.3f|%.0f|'%(s['count'],names[s['mode']],s['gpu_ms'],s['increment_ms'],s['draw_calls']))
lines+=['','Base 为同样石构/池水而隐藏效果。Lite 水流 4800 三角形，增强水花另 1536 三角形；每座涟漪 48 张双面遮罩平面。代理石构也含在总绘制调用中，后续应合并石构与重复环纹；此处保留分件方便定位。','',
'## 贴图与许可','',
'- 实际使用：[GodotLearning Stylized Water](https://godotlearning.com/shaders/stylized-water) 的 CC0 可平铺水纹法线（256/512），复用已导入项目的贴图。仅使用图像，材质为 Unreal 独立搭建；许可在 SourceArt/L3/WaterMirrorPrototype/GodotLearning/LICENSE.txt。',
'- 已下载备用：[OpenGameArt Drops / plaggy](https://opengameart.org/content/drops)，CC0，2048 PBR 水滴素材。作者页面和文件位于 SourceArt/L3/FountainPrototype/Sources/OGADrops；当前小样未导入这些 2K 图。',
'- 扩散环纹由材质计算，无新增环纹图片。','',
'## 下一阶段接入条件','',
'先确认小样观感，再适配最终喷泉出水口、盆沿及落点。正式表现只读取 AWML3MazeDirector::GetFountainProgress()、L3_FountainStarted、L3_M5Active 和世界/暂停状态，沿用现有 3 秒注水及 70cm 行程，不另起机关计时器。暂停冻结材质时钟；读档直接恢复水面和落水末端；记忆世界隐藏现实喷泉效果。之后验证重复拉杆、注水中暂停/读档、满水 M5 解锁，再做正式场景性能测量。','',
'本轮 L1/L2/L3 地图 SHA-256 与创建小样前一致。原始 CSV、截图和构建记录位于 SourceArt/L3/FountainPrototype。']
(ROOT/'Docs/L3/喷泉落水与水纹小样.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(summary,indent=2))
