import json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
root=base/'Artifacts/UI-v9/UI_Handoff_v9/Layout'
def curve(keys,ease):
 expr=str(float(keys[-1][1]))+'f'
 for a,b in reversed(list(zip(keys,keys[1:]))):
  t=f'FMath::Clamp((T-{float(a[0])}f)/{float(b[0]-a[0])}f,0.f,1.f)'
  if ease=='out_cubic':t=f'(1.f-FMath::Pow(1.f-({t}),3.f))'
  if ease=='in_out_sine':t=f'((1.f-FMath::Cos(PI*({t})))*.5f)'
  expr=f'(T<{float(b[0])}f?FMath::Lerp({float(a[1])}f,{float(b[1])}f,{t}):{expr})'
 return expr
rows=[]
for lang in ['EN','ZH']:
 d=json.loads((root/f'title_anim_{lang}.json').read_text(encoding='utf-8-sig'));sx=(760 if lang=='ZH' else 549)/d['canvas'][0];sy=sx
 rows.append('if('+('WMIsChinese()' if lang=='ZH' else '!WMIsChinese()')+'){')
 for p in sorted(d['parts'],key=lambda a:a['z']):
  vals={'opacity':'1.f','scale':'1.f','angle':'0.f'}
  for a in p.get('intro',[]) or []:
   prop=a['prop'];prop='opacity' if prop=='material.Reveal' else prop
   vals[prop]=curve(a['keys'],a.get('ease',''))
  for a in p.get('loop',[]) or []:
   if a.get('wave')=='sine':
    vals[a['prop']]=f'({vals.get(a["prop"],"1.f")}*({float(a["min"])}f+{float(a["max"]-a["min"])}f*(1.f+FMath::Sin(T*2.f*PI/{float(a["period"])}f+{float(a.get("phase",0))}f))*.5f))' if a['prop']=='opacity' else f'({float(a["min"])}f+{float(a["max"]-a["min"])}f*(1.f+FMath::Sin(T*2.f*PI/{float(a["period"])}f+{float(a.get("phase",0))}f))*.5f)'
  x,y=p['pos'];w,h=p['size'];rows.append(f'AnimatedPart(P,TEXT("{p["texture"]}"),{60+x*sx:.4f}f,{30+y*sy:.4f}f,{w*sx:.4f}f,{h*sy:.4f}f,[](float T){{return FVector({vals["scale"]},{vals["angle"]},{vals["opacity"]});}});')
 rows.append('}')
(base/'Source/WaterMirrorTown/WMDeliveryTitle.inl').write_text('\n'.join(rows),encoding='utf-8-sig')
