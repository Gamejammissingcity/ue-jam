import urllib.request,re,json,hashlib
from pathlib import Path
O=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj/SourceArt/L3/SignpostCandidates')
sources=json.loads((O/'sources.json').read_text())
for key,url,author in [('BlankSign','https://poly.pizza/m/lGC5MHYT85','Quaternius'),('WoodenSign','https://poly.pizza/m/mxyDWLsKer','iPoly3D'),('MultiSignpost','https://poly.pizza/m/3U2lj1gpeH','Kenney')]:
 html=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode();(O/(key+'-page.html')).write_text(html,encoding='utf-8');urls=re.findall(r'https://static\.poly\.pizza/[a-zA-Z0-9-]+\.glb',html)
 if not urls:print(key,'NO_GLB');continue
 blob=urllib.request.urlopen(urllib.request.Request(urls[0],headers={'User-Agent':'Mozilla/5.0'}),timeout=45).read();assert blob[:4]==b'glTF';(O/(key+'.glb')).write_bytes(blob)
 sources=[s for s in sources if s['name']!=key]+[dict(name=key,author=author,page=url,download=urls[0],license='CC0 / Public Domain, per model page',bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())];print(key,len(blob))
(O/'sources.json').write_text(json.dumps(sources,indent=2))
