import subprocess,hashlib,json
from pathlib import Path
R=Path(r'C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');repo=Path(r'C:/Users/tiany/ue-gj');O=R/'SourceArt/L3/CloudMechanismRepair';O.mkdir(parents=True,exist_ok=True)
commit=subprocess.check_output(['git','-C',str(repo),'rev-parse','delivery/l2-cloud-20261028'],text=True).strip();records=[]
for path in ['Content/Art/L2/CloudSample/SM_CloudPlatformSample.uasset','Content/Art/L2/CloudRendering/M_CreamCloud.uasset','Content/Art/L2/CloudRendering/M_CreamTimedCloud.uasset']:
 data=subprocess.check_output(['git','-C',str(repo),'show',commit+':'+path])
 if data.startswith(b'version https://git-lfs'):
  oid=next(l.split(':')[1] for l in data.decode().splitlines() if l.startswith('oid sha256:'));obj=repo/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;data=obj.read_bytes() if obj.exists() else subprocess.check_output(['git','-C',str(repo),'lfs','smudge'],input=data);assert hashlib.sha256(data).hexdigest()==oid
 p=R/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==data
 else:p.write_bytes(data)
 records.append(dict(path=path,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)))
for name in ['BuildL2CloudSample.py','RolloutL2CloudPlatforms.py','RefineL2CloudRendering.py']:
 data=subprocess.check_output(['git','-C',str(repo),'show',commit+':Scripts/'+name]);(O/name).write_bytes(data)
(O/'source.json').write_text(json.dumps(dict(commit=commit,assets=records),indent=2));print('L2_CLOUD_ASSETS_IMPORTED',len(records))
