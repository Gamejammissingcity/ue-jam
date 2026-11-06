import subprocess,hashlib,json
from pathlib import Path
R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');repo=Path(r'C:/Users/tiany/ue-gj');O=R/'SourceArt/L3/L1TreePalette';O.mkdir(parents=True,exist_ok=True);commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','main'],text=True).strip()
def blob(path):
 data=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path])
 if data.startswith(b'version https://git-lfs'):
  oid=next(l.split(':')[1] for l in data.decode().splitlines() if l.startswith('oid sha256:'));p=repo/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;data=p.read_bytes() if p.exists() else subprocess.check_output(['git','-C',str(repo),'lfs','smudge'],input=data);assert hashlib.sha256(data).hexdigest()==oid
 return data
paths=['Content/Art/L1/Materials/NatureCel/'+n+'.uasset' for n in ['M_L1_NatureCel','MI_Nature_Bark_NormalTree','MI_Nature_Leaves_NormalTree']]+['Content/Art/L1/Materials/NatureCel/WarmPalette/MI_Tree_'+n+'.uasset' for n in ['Sage','CoolGreen','Olive','Ochre','Rust','Terracotta']];rows=[]
for path in paths:
 data=blob(path);local=R/path;match=local.exists() and local.read_bytes()==data;rows.append(dict(path=path,main_sha256=hashlib.sha256(data).hexdigest(),local_matches_main=match));assert match,'Reference differs; do not overwrite: '+path
for path in ['Scripts/RestoreL1WarmNature.py','Scripts/UnifyL1NatureCelStyle.py','Scripts/TestL1TreeCelMaterials.py','SourceArt/L1/TGJ_L1_20261102/WarmNature/report.json']:
 (O/Path(path).name).write_bytes(blob(path))
path='SourceArt/L1/TGJ_L1_20261102/WarmNature/06_暖红树冠与草团.png';(O/'MainL1Reference.png').write_bytes(blob(path));(O/'main-source.json').write_text(json.dumps(dict(branch='main',commit=commit,materials=rows),indent=2));print(json.dumps(dict(commit=commit,verified_materials=len(rows),all_match=True)))
