import ast,json,struct,math
import numpy as np
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/SignpostApply';O.mkdir(parents=True,exist_ok=True)
source=R/'SourceArt/L3/SignpostCandidates';tree=ast.parse((R/'Scripts/ReviewL3SignpostModels.py').read_text())
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='glb'],type_ignores=[]),'<verified model reader>','exec'))
records=[]
for key,name in [('ArrowSign','A'),('WoodenSignCore','D')]:
 tri,colors,doc=glb(source/(key+'.glb'));grouped={}
 for color in np.unique(colors,axis=0):
  part=tri[np.max(np.abs(colors-color),axis=1)<1e-6]*100;v=part.reshape(-1,3);lo=v.min(0);hi=v.max(0);role='Board' if hi[0]-lo[0]>hi[2]-lo[2] else 'Post';assert role not in grouped;grouped[role]=part
 assert set(grouped)=={'Board','Post'}
 for role,part in grouped.items():
  points=part.reshape(-1,3);lo=points.min(0);hi=points.max(0);center=(lo+hi)/2;points=points-center;verts=points.copy();verts[:,1]*=-1
  path=O/(name+'_'+role+'.obj');lines=['o '+name+'_'+role]+['v %.6f %.6f %.6f'%tuple(p) for p in verts]+['vt %.6f %.6f'%(p[0]/200,p[2]/200) for p in points]
  for i in range(0,len(verts),3):lines.append('f '+' '.join('%d/%d'%(j+1,j+1) for j in [i,i+1,i+2]))
  path.write_text('\n'.join(lines));records.append(dict(type=name,part=role,name='SM_L3Sign_'+name+'_'+role,file=str(path),source=key+'.glb',size_cm=(hi-lo).tolist(),triangles=len(part),obj_y_reflected_for_unreal=True))
(O/'mesh-manifest.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))
