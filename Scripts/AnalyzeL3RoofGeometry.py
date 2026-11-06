import json,math
import numpy as np
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/RoofClosure';inv=json.loads((O/'inventory.json').read_text())
def read(p):
 v=[];f=[]
 for line in Path(p).read_text().splitlines():
  if line.startswith('v '):
   q=[float(x) for x in line.split()[1:4]];v.append([q[0],q[2],q[1]])
  elif line.startswith('f '):
   ids=[int(x.split('/')[0])-1 for x in line.split()[1:]]
   for j in range(1,len(ids)-1):f.append([ids[0],ids[j],ids[j+1]])
 v=np.array(v);return v,np.array(f)
def hits(tri,origin,direction):
 edge1=tri[:,1]-tri[:,0];edge2=tri[:,2]-tri[:,0];d=np.array(direction);h=np.cross(d,edge2);det=np.einsum('ij,ij->i',edge1,h);ok=np.abs(det)>1e-8
 invdet=np.zeros(len(det));invdet[ok]=1/det[ok];s=np.array(origin)-tri[:,0];b1=np.einsum('ij,ij->i',s,h)*invdet;q=np.cross(s,edge1);b2=np.dot(q,d)*invdet;t=np.einsum('ij,ij->i',edge2,q)*invdet
 return t[ok&(b1>=-1e-6)&(b2>=-1e-6)&(b1+b2<=1+1e-6)&(t>1e-3)]
out=[]
for e in inv['exports']:
 if not ('Building' in e['mesh'] or 'SM_CC0_' in e['mesh']):continue
 v,f=read(e['file']);tri=v[f];lo=v.min(0);hi=v.max(0);center=(lo+hi)/2;origin=[center[0],center[1],lo[2]+40]
 h=hits(tri,origin,[0,0,1]);roof=max(h)+origin[2] if len(h) else hi[2]
 results=[]
 for frac in [.5,.7,.82]:
  start=[center[0],center[1],lo[2]+(roof-lo[2])*frac];miss=[]
  for elev in [10,25,45,70,90]:
   for k in range(16 if elev<90 else 1):
    az=k*math.pi/8;el=math.radians(elev);d=[math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)]
    if not len(hits(tri,start,d)):miss.append([elev,k*22.5])
  results.append(dict(z=start[2],misses=miss,total=65))
 out.append(dict(mesh=e['mesh'],bounds=[lo.tolist(),hi.tolist()],roof_center=roof,probes=results))
(O/'geometry-audit.json').write_text(json.dumps(out,indent=2))
for r in out:print(Path(r['mesh']).name, 'bounds',r['bounds'],'roof',round(r['roof_center'],1),'misses',[len(p['misses']) for p in r['probes']])

from collections import defaultdict
for e in inv['exports']:
 if not ('Building' in e['mesh'] or 'Roof_Round' in e['mesh']):continue
 v,f=read(e['file']);tri=v[f];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/np.maximum(1e-12,2*area[:,None]);cent=tri.mean(1);groups=[defaultdict(float),defaultdict(float)]
 for axis in [0,1]:
  good=(np.abs(normal[:,axis])>.999)&(area>100)&(cent[:,2]>v[:,2].max()*.25)
  for pos,ar in zip(cent[good,axis],area[good]):groups[axis][round(float(pos),1)]+=float(ar)
 print(Path(e['mesh']).name, [[(k,round(a)) for k,a in sorted(g.items(),key=lambda t:-t[1])[:6]] for g in groups])

for e in inv['exports']:
 if not ('Building' in e['mesh'] or 'Roof_Round' in e['mesh']):continue
 v,f=read(e['file']);tri=v[f];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);ar=np.linalg.norm(cross,axis=1);n=cross/np.maximum(1e-9,ar[:,None]);ct=tri.mean(1)
 if 'Building' in e['mesh']:
  i=int(e['mesh'].split('Building')[-1].split('.')[0]);wx=[300,300,500,310,500,500,400,310][i];wy=[400,400,400,350,600,400,400,350][i]
  tops=[]
  for axis,value in [(0,wx),(0,-wx),(1,wy),(1,-wy)]:
   mask=(np.abs(n[:,axis])>.999)&(np.abs(ct[:,axis]-value)<.1);tops.append(round(float(tri[mask,:,2].max()),2))
  print('TOPS',i,tops)
 else:print('ARCHIVE ROOF LOCAL BOUNDS',v.min(0).tolist(),v.max(0).tolist())
