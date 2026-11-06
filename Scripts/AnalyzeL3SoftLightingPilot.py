import csv,json,statistics,hashlib,shutil
from pathlib import Path
R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/SoftLightingPilot';log=(R/'Saved/SoftLightingBenchmarkPolished.log').read_text(errors='replace');assert 'SOFT_LIGHT_BENCHMARK_OK' in log
run=json.loads((O/'benchmark-run.json').read_text());rows=[];dest=O/'CSV';dest.mkdir(exist_ok=True)
for c in run['cases']:
 p=Path(c['path']);raw=list(csv.reader(p.read_text('utf-8-sig').splitlines()));h=raw[0];data=[]
 for row in raw[1:]:
  try:
   d={k:float(row[h.index(k)]) for k in ['GPUTime','RHI/DrawCalls','DrawCall/Basepass']}
   if d['GPUTime']>0:data.append(d)
  except (ValueError,IndexError):pass
 assert len(data)==300,(p,len(data));data=data[30:];assert sum(d['DrawCall/Basepass']>0 for d in data)/len(data)>.95;vals=sorted(d['GPUTime'] for d in data);rows.append(dict(mode=c['mode'],round=c['round'],gpu_ms=statistics.median(vals),p95_ms=vals[int(len(vals)*.95)],draw_calls=statistics.median(d['RHI/DrawCalls'] for d in data)));shutil.copy2(p,dest/p.name)
summary=[]
for mode in ['A','B']:
 group=[r for r in rows if r['mode']==mode];summary.append(dict(mode=mode,gpu_ms=statistics.median(r['gpu_ms'] for r in group),draw_calls=statistics.median(r['draw_calls'] for r in group),round_medians=[r['gpu_ms'] for r in group],p95_ms=statistics.median(r['p95_ms'] for r in group)))
a,b=summary;b['increment_ms']=b['gpu_ms']-a['gpu_ms'];b['increment_percent']=100*b['increment_ms']/a['gpu_ms']
for f in ['campaign-hashes.json','source-asset-hashes.json']:assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in json.loads((O/f).read_text()).items())
report=dict(summary=summary,runs=rows,context=run['context'],frames_per_capture=300,discarded_frames=30,rounds=2,campaign_maps_and_shared_assets_unchanged=True);(O/'performance-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
