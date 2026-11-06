"""Make compact closed attic backing shells from exported existing roof envelopes."""
import ast,json,math
import numpy as np
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/RoofClosure'
inv=json.loads((O/'inventory.json').read_text());tree=ast.parse((R/'Scripts/AnalyzeL3RoofGeometry.py').read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['read','hits']],type_ignores=[]),'<roof geometry helpers>','exec'))
exports={e['mesh']:e for e in inv['exports']};audit=json.loads((O/'geometry-audit.json').read_text());made=[];N=16
def shell(name,tri,rect,bottom):
 cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);length=np.linalg.norm(cross,axis=1);nz=np.abs(cross[:,2])/np.maximum(length,1e-9);sloped=tri[(nz>.08)&(nz<.97)&(tri.mean(1)[:,2]>bottom-30)]
 xs=np.linspace(rect[0],rect[1],N+1);ys=np.linspace(rect[2],rect[3],N+1);verts=[];heights=[]
 for y in ys:
  for x in xs:
   h=hits(sloped,[x,y,bottom-50],[0,0,1]);assert len(h),(name,x,y)
   z=max(bottom+1,bottom-50+float(max(h))-1.5);verts.append([float(x),float(y),z]);heights.append(z)
 topcount=len(verts);verts += [[p[0],p[1],bottom] for p in verts.copy()]
 faces=[]
 def idx(x,y):return y*(N+1)+x
 for y in range(N):
  for x in range(N):
   a=idx(x,y);b=idx(x+1,y);c=idx(x+1,y+1);d=idx(x,y+1)
   faces += [(a,b,c),(a,c,d),(d+topcount,c+topcount,b+topcount),(d+topcount,b+topcount,a+topcount)]
 boundary=[idx(x,0) for x in range(N+1)]+[idx(N,y) for y in range(1,N+1)]+[idx(x,N) for x in range(N-1,-1,-1)]+[idx(0,y) for y in range(N-1,0,-1)]
 for j,a in enumerate(boundary):
  b=boundary[(j+1)%len(boundary)];faces += [(a,a+topcount,b+topcount),(a,b+topcount,b)]
 edges={}
 for f in faces:
  for a,b in zip(f,[f[1],f[2],f[0]]):
   key=tuple(sorted((a,b)));edges[key]=edges.get(key,0)+1
 assert all(n==2 for n in edges.values()),'Shell must be closed'
 path=O/'MeshSources'/(name+'.obj');path.parent.mkdir(exist_ok=True)
 path.write_text('\n'.join(['o '+name]+['v %.6f %.6f %.6f'%(p[0],-p[1],p[2]) for p in verts]+['vt %.6f %.6f'%(p[0]/300,p[2]/300) for p in verts]+['f '+' '.join('%d/%d'%(i+1,i+1) for i in f) for f in faces]))
 return dict(name=name,file=str(path),vertices=len(verts),triangles=len(faces),boundary_edges=0,obj_y_reflected_for_unreal=True,rect=rect,bottom=bottom),np.array(verts)[np.array(faces)]
for row in audit:
 if 'Building' not in row['mesh']:continue
 i=int(row['mesh'].split('Building')[-1].split('.')[0]);wx=[300,300,500,310,500,500,400,310][i];wy=[400,400,400,350,600,400,400,350][i];base=[1080,900,1390,1580,1150,970,1250,1650][i]-12
 v,f=read(exports[row['mesh']]['file']);tri=v[f];record,backing=shell('SM_L3RoofBacking%02d'%i,tri,[-wx-1,wx+1,-wy-1,wy+1],base)
 checks=0;missing=0;center=(np.array(row['bounds'][0])+np.array(row['bounds'][1]))/2
 for probe in row['probes']:
  origin=[float(center[0]),float(center[1]),probe['z']]
  for el in [10,25,45,70,90]:
   for k in range(16 if el<90 else 1):
    elev=math.radians(el);az=k*math.pi/8;direction=[math.cos(elev)*math.cos(az),math.cos(elev)*math.sin(az),math.sin(elev)]
    checks+=1
    if not len(hits(tri,origin,direction)) and not len(hits(backing,origin,direction)):missing+=1
 assert missing==0,(i,missing)
 record.update(source_mesh=row['mesh'],ray_checks=checks,remaining_misses=missing);made.append(record)
roofrow=next(a for a in inv['actors'] if a['label']=='L3ArchiveClosure_ContinuousRoof')
assert all(abs(v)<1e-5 for v in roofrow['rotation'])
p=roofrow['pos'];s=roofrow['scale'];v,f=read(exports[roofrow['mesh']]['file'])
rect=[(20328-p[0])/s[0],(23672-p[0])/s[0],(3148-p[1])/s[1],(5312-p[1])/s[1]]
record,backing=shell('SM_L3ArchiveRoofBacking',v[f],rect,(3010-p[2])/s[2]);record.update(source_mesh=roofrow['mesh'],archive=True);made.append(record)
(O/'backing-manifest.json').write_text(json.dumps(made,indent=2))
print(json.dumps([dict(name=r['name'],triangles=r['triangles'],remaining_misses=r.get('remaining_misses'),boundary_edges=r['boundary_edges']) for r in made],indent=2))
