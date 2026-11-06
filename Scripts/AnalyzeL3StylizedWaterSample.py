import csv,json,re,statistics,shutil,hashlib
from pathlib import Path
ROOT=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype';dest=OUT/'StyleSoloBenchmarkCSV';dest.mkdir(exist_ok=True)
runs=[]
def quant(a,q):
 a=sorted(a);t=(len(a)-1)*q;i=int(t);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(t-i)
for p in sorted((ROOT/'Saved/Profiling/CSV').glob('WaterMirrorStyleSolo_*.csv')):
 match=re.fullmatch(r'WaterMirrorStyleSolo_(B|C)_(1|16)_R([12])\.csv',p.name);assert match,p
 rows=list(csv.reader(p.open(encoding='utf-8-sig')));h=rows[0];data=[]
 for row in rows[1:]:
  try:
   d={k:float(row[i]) for i,k in enumerate(h) if k in ['GPUTime','RHI/DrawCalls','DrawCall/Basepass'] or k.startswith('GPU/')}
   assert d['GPUTime']>0
   data.append(d)
  except (ValueError,KeyError,IndexError):pass
 assert len(data)==300,(p,len(data));data=data[30:]
 assert sum(r['DrawCall/Basepass']>0 for r in data)/len(data)>.95
 med={k:statistics.median(r[k] for r in data) for k in data[0]}
 if match[1]=='B':assert med.get('GPU/SingleLayerWater',0)>0,'B water is not visible'
 runs.append(dict(mode=match[1],count=int(match[2]),round=int(match[3]),gpu_median_ms=med['GPUTime'],p95_ms=quant([d['GPUTime'] for d in data],.95),water_pass_ms=med.get('GPU/SingleLayerWater',0),translucency_pass_ms=med.get('GPU/Translucency',0),draw_calls=med['RHI/DrawCalls'],raw=p.name))
 shutil.copy2(p,dest/p.name)
assert len(runs)==8,('All eight captures are required',len(runs))
summary=[]
for count in [1,16]:
 for mode in ['C','B']:
  group=[r for r in runs if r['mode']==mode and r['count']==count]
  summary.append(dict(mode=mode,scenario='close overhead high coverage' if count==1 else '16 pools wide fixed view',count=count,**{k:statistics.median(r[k] for r in group) for k in ['gpu_median_ms','p95_ms','water_pass_ms','translucency_pass_ms','draw_calls']},round_medians_ms=[r['gpu_median_ms'] for r in group]))
before=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
report=dict(gpu='RTX 4060 Laptop',context='Same editor window and realtime invalidation as first A/B; 1 pool is now a close overhead high-coverage camera, not the old distant single-pool camera. No other GPU test was run in parallel.',captured_frames=300,discarded_frames=30,rounds=2,runs=runs,summary=summary,no_campaign_changes=True,recommended_candidate='C stylized opaque water for current L3 art/exposure; B remains a physical-water alternative',tradeoff='C has no physical transparency, refraction or reflected scene. Uses two moving ripple textures and emissive shading.')
(OUT/'style-performance-report.json').write_text(json.dumps(report,indent=2))
with (OUT/'style-performance-summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
 keys=['mode','scenario','gpu_median_ms','p95_ms','water_pass_ms','translucency_pass_ms','draw_calls'];w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows({k:r[k] for k in keys} for r in summary)
print(json.dumps(summary,indent=2))
