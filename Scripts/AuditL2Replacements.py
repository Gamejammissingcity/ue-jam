import unreal as u,json,math,traceback
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'Artifacts/L2ReplacementAcceptance';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sub.get_all_level_actors());report={'parts':[],'old_visuals':[],'checks':{},'errors':[]}
for a in aa:
 label=a.get_actor_label()
 if a.actor_has_tag('L2UserPackArt'):
  c=a.static_mesh_component;b,e=a.get_actor_bounds(False);report['parts'].append(dict(label=label,mesh=c.static_mesh.get_path_name(),position=list(a.get_actor_location().to_tuple()),rotation=[a.get_actor_rotation().pitch,a.get_actor_rotation().yaw,a.get_actor_rotation().roll],scale=list(a.get_actor_scale3d().to_tuple()),center=list(b.to_tuple()),extent=list(e.to_tuple()),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],tags=[str(x) for x in a.tags],collision=a.get_actor_enable_collision()))
 if label.startswith(('L2Art_Lever','L2Art_WellMasonry')) or (label.startswith('L2Interior_Stair') and label[len('L2Interior_Stair'):].isdigit()):
  report['old_visuals'].append(dict(label=label,materials=[c.get_material(i).get_name() if c.get_material(i) else None for c in a.get_components_by_class(u.StaticMeshComponent) for i in range(c.get_num_materials())],collision=a.get_actor_enable_collision()))
for name in ['VerifyL2UserPack.py','VerifyL2PharmacyPatches.py','VerifyL2PotionSeals.py','VerifyL2Terraces.py','VerifyL2WarmLighting.py']:
 try:exec(compile((r/'Scripts'/name).read_text(encoding='utf-8-sig'),name,'exec'),{});report['checks'][name]=True
 except Exception:report['checks'][name]=False;report['errors'].append(dict(check=name,error=traceback.format_exc()))
aa=list(sub.get_all_level_actors());stair=next(a for a in aa if a.get_actor_label()=='L2Pack_InteriorStairs');mesh=stair.static_mesh_component.static_mesh;task=u.AssetExportTask();task.object=mesh;task.filename=str(out/'stair.obj');task.automated=True;task.prompt=False;task.replace_identical=True;task.exporter=u.StaticMeshExporterOBJ();u.Exporter.run_asset_export_task(task)
# Compare visible stair surface with the 27 authoritative collision treads.
verts=[];faces=[];tr=stair.get_actor_transform()
for line in (out/'stair.obj').read_text().splitlines():
 s=line.split()
 if not s:continue
 if s[0]=='v':
  x,z,y=map(float,s[1:4]);v=u.MathLibrary.transform_location(tr,u.Vector(x,y,z));verts.append(tuple(v.to_tuple()))
 if s[0]=='f':
  ids=[int(x.split('/')[0])-1 for x in s[1:]]
  for j in range(1,len(ids)-1):faces.append([ids[0],ids[j],ids[j+1]])
samples=[]
for i in range(27):
 x=1430;y=-770+(i+.5)*32;hits=[]
 for f in faces:
  a,b,c=[verts[k] for k in f];den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-8:continue
  p=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;q=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;t=1-p-q
  if min(p,q,t)>=-.00001:hits.append(p*a[2]+q*b[2]+t*c[2])
 height=max(hits) if hits else None;samples.append(dict(step=i,collision_top=(i+1)*20,visual_top=height,difference=None if height is None else height-(i+1)*20))
report['stair_alignment']=samples
(out/'audit.json').write_text(json.dumps(report,indent=2));u.log('L2_REPLACEMENT_AUDIT_COMPLETE')
