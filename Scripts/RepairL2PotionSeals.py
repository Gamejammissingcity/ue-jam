import unreal as u,math,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/PotionSealRepair';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
src=(r/'Scripts/RepairL2Terraces.py').read_text(encoding='utf-8-sig');exec(src[src.index('def imp('):src.index('def bevel(')])
def disc(name,radius,depth,petals,amount):
 n=64;verts=[]
 for x,scale in [(0,.90),(.25,1),(depth-.25,1),(depth,.83)]:
  for i in range(n):
   t=math.tau*i/n;rr=radius*scale*(1+amount*math.cos(petals*t));verts.append((x,rr*math.cos(t),rr*math.sin(t)))
 faces=[]
 for j in range(3):
  for i in range(n):a=j*n+i+1;b=j*n+(i+1)%n+1;faces.append((a,b,b+n,a+n))
 faces.extend([tuple(range(n,0,-1)),tuple(range(3*n+1,4*n+1))]);return imp(name,verts,faces)
wax=disc('SM_ScallopedWaxSeal',6,1.25,9,.07);gold=disc('SM_EmbossedFlowerSeal',2.4,.55,5,.24)
report=[]
for p in sub.get_all_level_actors():
 if not isinstance(p,u.WML2CloudPiece) or p.kind!=u.L2CloudKind.TARGET or p.index!=0:continue
 cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionLabelFinal')];assert len(cs)==3
 paper=next(c for c in cs if 'ReadablePaperSeal' in c.get_name());wc=next(c for c in cs if 'WaxFlowerSeal' in c.get_name());gc=next(c for c in cs if 'WaxSealGoldCentre' in c.get_name())
 body=next(c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionTarget') and c.static_mesh and 'SM_Potion_' in c.static_mesh.get_name());radius=body.static_mesh.get_bounds().box_extent.x*body.get_world_scale().x;width=min(34,radius*1.1)
 # Thin closed paper follows the bottle circumference; clipped corners and curled lower edge.
 verts=[];n=12
 for back in [0,1]:
  for row in [0,1]:
   for i in range(n+1):
    y=(i/n-.5)*width;z=(-14.5 if row==0 else 14.5)+(1.0 if row==0 and i in [0,n] else -1.0 if row==1 and i in [0,n] else 0);x=math.sqrt(max(0,radius*radius-y*y))-radius+(.65*(abs(y)/(width/2))**4 if row==0 else 0)-back*.25;verts.append((x,y,z))
 faces=[];stride=n+1;layer=stride*2
 for i in range(n):
  a=i+1;b=a+1;faces.extend([(a,b,b+stride,a+stride),(a+layer,a+stride+layer,b+stride+layer,b+layer),(a+layer,b+layer,b,a),(a+stride,b+stride,b+stride+layer,a+stride+layer)])
 faces.extend([(1,1+stride,1+stride+layer,1+layer),(stride,stride+layer,2*stride+layer,2*stride)])
 mesh=imp('SM_CurvedPotionPaper_%02d'%len(report),verts,faces)
 pos=paper.get_world_location();rot=paper.get_world_rotation();forward=rot.get_forward_vector()
 for c,m,loc in [(paper,mesh,pos),(wc,wax,pos+forward*.35),(gc,gold,pos+forward*1.6)]:
  c.set_static_mesh(m);c.set_world_scale3d(u.Vector(1,1,1));c.set_world_location(loc,False,False);c.set_world_rotation(rot,False,False);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
 report.append(str(p.id))
assert len(report)==7
assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(targets=report,parts_per_target=3),indent=2));u.log('POTION_SEAL_REPAIR_OK')
