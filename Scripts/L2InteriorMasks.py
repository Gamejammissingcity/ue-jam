"""Actual house-body footprints, excluding projecting balconies and eaves."""
import math,json
from pathlib import Path
def house_interiors(report,layout,include_background=True):
 result=[[(190,-920),(1760,-920),(1760,1220),(190,1220)]]
 for p in report['placements']:
  row=layout[p['template']];w,d=row[4],row[5]
  if p['template']%4==3:w=min(w,620);d=min(d,700)
  s=p['scale'];a=math.radians(p['yaw']);co=math.cos(a);si=math.sin(a)
  result.append([(p['x']+s*(x*co-y*si),p['y']+s*(x*si+y*co)) for x,y in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]])
 if include_background:
  root=Path(__file__).resolve().parents[1]/'SourceArt/L2/PCGBuildings'
  for name in ['background-town-report.json','front-background-report.json','town-enclosure-report.json']:
   file=root/name
   if file.exists():result.extend(house_interiors(json.loads(file.read_text()),layout,False)[1:])
 return result
