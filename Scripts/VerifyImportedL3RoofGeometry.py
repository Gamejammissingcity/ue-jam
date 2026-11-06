import ast,json,math
import numpy as np
from collections import Counter
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/RoofClosure'
tree=ast.parse((R/'Scripts/AnalyzeL3RoofGeometry.py').read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['read','hits']],type_ignores=[]),'<geometry helpers>','exec'))
manifest=json.loads((O/'backing-manifest.json').read_text());audit=json.loads((O/'geometry-audit.json').read_text());inv=json.loads((O/'inventory.json').read_text());exports={e['mesh']:e for e in inv['exports']};results=[]
for rec in manifest:
 v,f=read(O/'ImportedMeshAudit'/(rec['name']+'.obj'));tri=v[f];edges=Counter()
 ids={};weld=[]
 for p in v:
  key=tuple(round(float(q),3) for q in p);ids.setdefault(key,len(ids));weld.append(ids[key])
 for face in f:
  a,b,c=[weld[i] for i in face]
  for p,q in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((p,q)))]+=1
 assert all(x==2 for x in edges.values()),(rec['name'],Counter(edges.values()))
 source=np.array([[float(x) for x in line.split()[1:4]] for line in Path(rec['file']).read_text().splitlines() if line.startswith('v ')])
 if rec.get('obj_y_reflected_for_unreal'):source[:,1]*=-1
 assert np.max(np.abs(v.min(0)-source.min(0)))<.005 and np.max(np.abs(v.max(0)-source.max(0)))<.005,rec['name']
 oldv,oldf=read(exports[rec['source_mesh']]['file']);oldtri=oldv[oldf]
 if rec.get('archive'):
  center=[sum(rec['rect'][:2])/2,sum(rec['rect'][2:])/2];probes=[dict(z=rec['bottom']+(v[:,2].max()-rec['bottom'])*f) for f in [.3,.55,.8]]
 else:
  a=next(x for x in audit if x['mesh']==rec['source_mesh']);center=((np.array(a['bounds'][0])+np.array(a['bounds'][1]))/2)[:2];probes=a['probes']
 missed=0;checks=0
 for probe in probes:
  origin=[float(center[0]),float(center[1]),probe['z']]
  for el in [10,25,45,70,90]:
   for k in range(16 if el<90 else 1):
    elev=math.radians(el);az=k*math.pi/8;d=[math.cos(elev)*math.cos(az),math.cos(elev)*math.sin(az),math.sin(elev)]
    checks+=1
    if not len(hits(oldtri,origin,d)) and not len(hits(tri,origin,d)):missed+=1
 assert missed==0,(rec['name'],missed)
 results.append(dict(mesh=rec['name'],triangles=len(f),boundary_edges=0,geometry_bounds_match=True,ray_checks=checks,remaining_misses=0))
(O/'imported-geometry-validation.json').write_text(json.dumps(dict(meshes=results,total_ray_checks=sum(r['ray_checks'] for r in results),remaining_misses=0,all_closed_manifold=True),indent=2))
print('IMPORTED_ROOF_GEOMETRY_OK meshes=%d rays=%d'%(len(results),sum(r['ray_checks'] for r in results)))
