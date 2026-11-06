import urllib.request,json,re,zipfile,hashlib,io
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/SignpostCandidates';O.mkdir(parents=True,exist_ok=True)
sources=[]
for key,url in [('ArrowSign','https://poly.pizza/m/dwmvPHHCdq'),('InfoSign','https://poly.pizza/m/Kg1kxfrItG'),('TownSign','https://poly.pizza/m/VSZubp0ru3')]:
 html=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode()
 (O/(key+'-page.html')).write_text(html,encoding='utf-8')
 m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',html,re.S)
 data=json.loads(m.group(1)) if m else {}
 (O/(key+'-page-data.json')).write_text(json.dumps(data,indent=2))
 def walk(x,p=''):
  out=[]
  if isinstance(x,dict):
   for k,v in x.items():out+=walk(v,p+'.'+k)
  elif isinstance(x,list):
   for i,v in enumerate(x):out+=walk(v,p+'.'+str(i))
  elif isinstance(x,str) and any(s in x for s in ['.glb','.gltf','.fbx','.png','.jpg','CC0']):out.append([p,x])
  return out
 found=walk(data);print(key, json.dumps(found,ensure_ascii=False)[:2400]);sources.append(dict(key=key,page=url))
url='https://kenney.nl/media/pages/assets/survival-kit/4065a8185b-1712149243/kenney_survival-kit.zip'
blob=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=80).read();(O/'kenney_survival-kit.zip').write_bytes(blob);z=zipfile.ZipFile(io.BytesIO(blob))
names=[n for n in z.namelist() if any(k in n.lower() for k in ['signpost','license.txt','colormap'])];print('KENNEY',names)
for n in names:
 p=(O/'Kenney'/n).resolve();assert p.is_relative_to((O/'Kenney').resolve());p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
sources.append(dict(key='KenneySurvival',page='https://kenney.nl/assets/survival-kit',download=url,sha256=hashlib.sha256(blob).hexdigest(),selected_files=names))
(O/'sources.json').write_text(json.dumps(sources,indent=2))
