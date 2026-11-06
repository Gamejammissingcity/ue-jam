import csv,json,re,statistics,shutil,hashlib
from pathlib import Path
ROOT=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype'
raw=ROOT/'Saved/Profiling/CSV';dest=OUT/'BenchmarkCSV';dest.mkdir(exist_ok=True)
runs=[]
def percentile(a,q):
 a=sorted(a);t=(len(a)-1)*q;i=int(t);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(t-i)
for p in sorted(raw.glob('WaterMirrorV3_*.csv')):
 m=re.fullmatch(r'WaterMirrorV3_(Flat|A|B)_(1|16)_R([12])\.csv',p.name);assert m,p
 rows=list(csv.reader(p.open(encoding='utf-8-sig')));header=rows[0];data=[]
 for row in rows[1:]:
  try:
   rowdata={k:float(row[i]) for i,k in enumerate(header) if k in ['GPUTime','FrameTime','RHI/DrawCalls','DrawCall/Basepass'] or k.startswith('GPU/')}
   assert rowdata['GPUTime']>0
   data.append(rowdata)
  except (ValueError,IndexError,KeyError):pass
 assert len(data)==300,(p,len(data))
 data=data[30:]
 active=sum(r['DrawCall/Basepass']>0 for r in data)/len(data)
 assert active>.95,(p,'Viewport not rendering',active)
 sample={k:statistics.median(r[k] for r in data) for k in data[0]}
 runs.append(dict(mode=m[1],count=int(m[2]),round=int(m[3]),frames=len(data),rendering_fraction=active,gpu_median_ms=sample['GPUTime'],gpu_p95_ms=percentile([r['GPUTime'] for r in data],.95),medians=sample,raw=p.name))
 shutil.copy2(p,dest/p.name)
assert len(runs)==12
summary=[]
for count in [1,16]:
 base=statistics.median(r['gpu_median_ms'] for r in runs if r['count']==count and r['mode']=='Flat')
 for mode in ['Flat','A','B']:
  group=[r for r in runs if r['count']==count and r['mode']==mode]
  med=statistics.median(r['gpu_median_ms'] for r in group)
  summary.append(dict(mode=mode,count=count,gpu_median_ms=med,p95_ms=statistics.median(r['gpu_p95_ms'] for r in group),delta_vs_flat_ms=med-base,round_medians_ms=[r['gpu_median_ms'] for r in group],draw_calls=statistics.median(r['medians']['RHI/DrawCalls'] for r in group),water_pass_ms=statistics.median(r['medians'].get('GPU/SingleLayerWater',0) for r in group),translucency_pass_ms=statistics.median(r['medians'].get('GPU/Translucency',0) for r in group)))
protected=json.loads((OUT/'campaign-hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
report=dict(gpu='NVIDIA GeForce RTX 4060 Laptop GPU',driver='592.82',engine='5.8.4',context='Editor offscreen with realtime viewport and explicit invalidation; window 1920x1080, screen percentage 100, cap 120fps; same fixed camera and geometry; not packaged-game performance.',warmup_seconds=5,captured_frames=300,discarded_frames=30,rounds=2,runs=runs,summary=summary,no_campaign_changes=True,notes=['Flat is a synthetic unlit flat-color reference, not the original campaign MI_Mirror.','GPUTime is whole editor frame, including SlateUI; compare matched cases, not an isolated material timer.','Two rounds quantify repeat variation; deltas within that variation are inconclusive.','V2 was discarded because the viewport was not continuously rendering. Only V3 is used.'])
(OUT/'performance-report.json').write_text(json.dumps(report,indent=2))
with (OUT/'performance-summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
 fields=['mode','count','gpu_median_ms','p95_ms','delta_vs_flat_ms','draw_calls','water_pass_ms','translucency_pass_ms'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:r[k] for k in fields} for r in summary)
print(json.dumps(summary,indent=2))
