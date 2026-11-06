import urllib.request,json,re,hashlib
from pathlib import Path
R=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/SignpostCandidates'
sources=[]
for key,page in [('ArrowSign','https://poly.pizza/m/dwmvPHHCdq'),('InfoSign','https://poly.pizza/m/Kg1kxfrItG'),('TownSign','https://poly.pizza/m/VSZubp0ru3')]:
 html=(O/(key+'-page.html')).read_text(encoding='utf-8')
 urls=re.findall(r'https://static\.poly\.pizza/[a-zA-Z0-9-]+\.glb',html);assert urls,key
 url=urls[0];blob=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45).read();assert blob[:4]==b'glTF'
 (O/(key+'.glb')).write_bytes(blob)
 sources.append(dict(name=key,author='Quaternius',page=page,download=url,license='CC0 / Public Domain, per model page',sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob)))
 print(key,url,len(blob))
(O/'sources.json').write_text(json.dumps(sources,indent=2))
bad=O/'kenney_survival-kit.zip'
if bad.exists() and bad.read_bytes()[:2]!=b'PK':bad.rename(O/'kenney-download-response.html')
