"""Two PCG sample quarters flanking the apothecary forecourt; preserve the outer 24 placements."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
s=(root/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig')
s=s.replace("bak=R/'Artifacts/L2_before_layers_mix_edges.umap'","bak=R/'Artifacts/L2_before_dense_forecourt.umap'")
layout=root/'SourceArt/L2/PCGBuildings/before-dense-sample.json'
if not layout.exists():layout.write_text((root/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text())
s=s.replace("d=json.loads(baseline.read_text());", "d=json.loads((out/'before-dense-sample.json').read_text());")
s=s.replace('20261107','20261109')
s=s.replace("'residential':24,'merchant':14,'narrow':8,'tower':2","'residential':32,'merchant':19,'narrow':10,'tower':3")
s=s.replace('overlap(poly,p,80)','overlap(poly,p,15)').replace('bc!=48','bc!=64').replace('assert bc==48','assert bc==64')
start=s.index('for i,p in enumerate(front):');end=s.index('def graph(path,branches):')
replacement='''# Freeze the outer half of the PCG town exactly; rebuild only the two sample quarters.
ordered=sorted(d['placements'],key=lambda p:((p['x']+650)**2+p['y']**2))
near=ordered[:24];far=ordered[24:]
for p in far:
 pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(p['x'],p['y'],p['z']),rotation=u.Rotator(pitch=0,yaw=p['yaw'],roll=0),scale=u.Vector(p['scale'],p['scale'],p.get('scale_z',p['scale'])));pt.seed=20261109+len(placements);pt.density=1;buckets[p['template']].append(pt);placements.append(dict(p));polys.append(p['footprint']);counts[p['kind']]+=1
# Use the actual curved street control points rather than axis-aligned rows.
curve_source=(R/'Scripts/BuildL2PCGStreetfront.py').read_text(encoding='utf-8-sig')
controls=[];exec(curve_source[curve_source.index('def curve'):curve_source.index('paths=[')])
streets=[(name,curve(cp),side) for name,cp,side,target in d['road_paths'] if name in ['North','South']]
front=[];second=0;sample_counts={'North':0,'South':0};sample_roles={}
for tier in ['SampleFront','SampleRear']:
 for name,pts,side in streets:
  desired=10 if tier=='SampleFront' else 10
  candidates=[i for i in range(5,len(pts)-5) if -4500<pts[i][0]<2400];candidates.sort(key=lambda i:abs(pts[i][0]+700))
  placed=0
  for repeat in range(10):
   if placed>=desired:break
   for i in candidates:
    if placed>=desired:break
    available=[k for k in quotas if counts[k]<quotas[k]]
    preferred=([k for k in ['merchant','residential'] if k in available] if tier=='SampleFront' else [k for k in ['residential','narrow','tower'] if k in available]) or available
    kind=rng.choice(preferred);old=rng.choice(near);p=pts[i];q=pts[i+1];a=math.atan2(q[1]-p[1],q[0]-p[0]);yaw=math.degrees(a)+(0 if side==1 else 180)+rng.uniform(-3,3)
    offset=rng.uniform(650,850) if tier=='SampleFront' else rng.uniform(1350,2350)
    x=p[0]-math.sin(a)*side*offset;y=p[1]+math.cos(a)*side*offset
    if make(old,kind,tier+'_'+name,x,y,yaw):
     placed+=1;sample_counts[name]+=1
     if tier=='SampleFront':front.append(placements[-1])
     else:second+=1
# Fill any masked gaps within these same two quarters, preserving street-facing orientation.
for attempt in range(45000):
 if len(placements)>=64:break
 name,pts,side=streets[attempt%2];i=rng.randrange(12,len(pts)-12);p=pts[i];q=pts[i+1]
 if not -4500<p[0]<2400:continue
 a=math.atan2(q[1]-p[1],q[0]-p[0]);offset=rng.uniform(650,2900);kind=next(k for k in quotas if counts[k]<quotas[k]);old=rng.choice(near)
 if make(old,kind,'SampleInfill_'+name,p[0]-math.sin(a)*side*offset,p[1]+math.cos(a)*side*offset,math.degrees(a)+(0 if side==1 else 180)+rng.uniform(-8,8)):sample_counts[name]+=1;second+=1
assert len(placements)==64 and counts==quotas,(len(placements),counts,sample_counts)
assert min(sample_counts.values())>=8,sample_counts
'''
s=s[:start]+replacement+s[end:]
s=s.replace("d.update(placements=placements,front_row=len(front),second_row=second", "d.update(sample_quarters=sample_counts,frozen_outer_buildings=24,visual_building_gap_cm=15,background_non_explorable=True,placements=placements,front_row=len(front),second_row=second")
s=s.replace("u.log('L2_LAYERS_EDGES_OK '","u.log('L2_DENSE_FORECOURT_OK '+str(sample_counts)+' '")
exec(compile(s,'BuildL2TownLayers-sample-quarters','exec'))

