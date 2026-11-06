import subprocess,json,hashlib
from pathlib import Path
repo=Path(r'C:/Users/tiany/ue-gj');R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');O=R/'SourceArt/L3/L2SkyMigration';O.mkdir(parents=True,exist_ok=True)
branch='delivery/l2-cloud-20261028';commit=subprocess.check_output(['git','-C',str(repo),'rev-parse',branch],text=True).strip();path='Content/Art/L2/Sky/M_L2_CyanPaintedSky.uasset';data=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path]);
if data.startswith(b'version https://git-lfs'):
 oid=next(line.split(':',1)[1] for line in data.decode().splitlines() if line.startswith('oid sha256:'));obj=repo/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid
 data=obj.read_bytes() if obj.exists() else subprocess.check_output(['git','-C',str(repo),'lfs','smudge'],input=data,timeout=120)
 assert hashlib.sha256(data).hexdigest()==oid and not data.startswith(b'version https://git-lfs')
target=R/path;target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():assert target.read_bytes()==data,'Existing material differs; do not overwrite'
else:target.write_bytes(data)
files={}
for source in ['Scripts/StyleL2CyanSky.py','Scripts/RefineL2Sky.py','SourceArt/L2/Sky/RefinedPaintedSky.hlsl']:
 result=subprocess.run(['git','-C',str(repo),'show',commit+':'+source],capture_output=True)
 if result.returncode==0:
  dest=O/Path(source).name;dest.write_bytes(result.stdout);files[source]=hashlib.sha256(result.stdout).hexdigest()
(O/'source.json').write_text(json.dumps(dict(branch=branch,commit=commit,material=path,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),references=files),indent=2));print(json.dumps(dict(commit=commit,bytes=len(data),imported=path)))
