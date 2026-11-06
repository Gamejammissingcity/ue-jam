import subprocess,hashlib,json
from pathlib import Path
root=Path.cwd();out=root/'SourceArt/L2/TreePalette';out.mkdir(parents=True,exist_ok=True);paths=['Content/Art/L1/Materials/MixedForest/MI_Common_Cool.uasset','Content/Art/L1/Materials/MixedForest/MI_Common_Pine.uasset','Content/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree.uasset','Content/Art/L1/Materials/NatureCel/M_L1_NatureCel.uasset'];rows=[]
for p in paths:
 b=subprocess.run(['git','show','main:'+p],capture_output=True,check=True).stdout;actual=hashlib.sha256((root/p).read_bytes()).hexdigest();expected=next((line.split(':',1)[1] for line in b.decode().splitlines() if line.startswith('oid sha256:')),None) if b.startswith(b'version https://git-lfs') else hashlib.sha256(b).hexdigest();assert actual==expected,p;rows.append(dict(path=p,sha256=actual,matches_main=True))
(out/'main-reference.json').write_text(json.dumps(dict(commit=subprocess.check_output(['git','rev-parse','main']).decode().strip(),references=rows),indent=2));print('Main L1 material references verified:',len(rows))
