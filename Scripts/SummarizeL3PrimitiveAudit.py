import json,collections
from pathlib import Path
R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/PrimitiveAudit20261106';p=O/'inventory.json';d=json.loads(p.read_text())
for r in d['visible_primitives']:
 n=r['label']
 if n=='FountainWater':r['category']='technical_water_carrier'
 elif n=='L3Art_Fountain_Pipe':r['category']='unfinished_lever_pipe'
 elif n in ['N2_Ledge','M3_RoofTop']:r['category']='unfinished_roof_route'
 elif n in ['TimedCloud1','TimedCloud2']:r['category']='unfinished_timed_platform'
 elif n=='TimedReturnStable':r['category']='unfinished_cloud_stable_platform'
d['counts']=dict(collections.Counter(r['category'] for r in d['visible_primitives']));d['switchable_steps_by_state']={f'A{a}_B{b}':sum(r.get('stair_group') in [1,2] and r.get('orientation')==(a if r.get('stair_group')==1 else b) for r in d['visible_primitives']) for a in [0,1] for b in [0,1]};p.write_text(json.dumps(d,ensure_ascii=False,indent=2));print(json.dumps(dict(counts=d['counts'],states=d['switchable_steps_by_state'],spheres=[r['label'] for r in d['visible_primitives'] if '/Sphere.' in r['mesh']]),ensure_ascii=False))
