from pathlib import Path
import subprocess,hashlib,json,shutil
r=Path.cwd();source=Path('C:/Users/tiany/.codex-clean/worktrees/l3-public-interfaces/ue-gj');out=r/'SourceArt/L2/WaterMirrorFromL3';out.mkdir(parents=True,exist_ok=True);branch='origin/integration/l3-public-interfaces';files=['Content/Art/L3/WaterMirrorPrototype/Materials/MI_L3StylizedWater_Available.uasset','Content/Art/L3/WaterMirrorPrototype/Materials/M_C_StylizedOpaque.uasset']+['Content/Art/L3/WaterMirrorPrototype/Textures/'+n+'.uasset' for n in ['T_RippleBroad','T_RippleFine','T_WaterReference1K']];records=[]
for p in files:
 blob=subprocess.check_output(['git','show',branch+':'+p]);expected=next(x.split(':',1)[1] for x in blob.decode().splitlines() if x.startswith('oid sha256:')) if blob.startswith(b'version https://git-lfs') else hashlib.sha256(blob).hexdigest();src=source/p;assert hashlib.sha256(src.read_bytes()).hexdigest()==expected,p;dst=r/p
 if dst.exists():assert hashlib.sha256(dst.read_bytes()).hexdigest()==expected,'Different destination: '+p
 else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 records.append(dict(path=p,sha256=expected))
(out/'provenance.json').write_text(json.dumps(dict(branch=branch,commit=subprocess.check_output(['git','rev-parse',branch]).decode().strip(),files=records),indent=2))
obj=r/'SourceArt/L2/InteriorFinal/SM_L2OvalMirrorGlass.obj';backup=out/'Glass.before.obj'
if not backup.exists():shutil.copy2(obj,backup)
lines=obj.read_text().splitlines();v=[list(map(float,x.split()[1:4])) for x in lines if x.startswith('v ')];faces=[x.split()[1:] for x in lines if x.startswith('f ')];uv=['vt %.7f %.7f'%((x+44)/88,(z-10)/140) for x,y,z in v];new=[x for x in lines if not x.startswith(('vt ','f '))]+uv+['f '+' '.join(a.split('/')[0]+'/'+a.split('/')[0] for a in f) for f in faces];(out/'SM_L2OvalMirrorGlass_UV.obj').write_text('\n'.join(new));print('Verified integration assets:',len(records),'UV vertices:',len(v))
