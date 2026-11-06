"""Clone one Memory street corner into an isolated lighting comparison map."""
import unreal as u,json,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SoftLightingPilot';O.mkdir(parents=True,exist_ok=True);BASE='/Game/Art/L3/SoftLightingPilot';MAP='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').glob('L[123]/*.umap')};(O/'campaign-hashes.json').write_text(json.dumps(protected,indent=2));assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
records=[];buckets={};source_materials={}
def inside(p):return 16500<=p.x<=22000 and 6200<=p.y<=11200 and -250<=p.z<=2600
for a in sc.get_all_level_actors():
 if a.actor_has_tag('Reality'):continue
 try:
  if a.get_editor_property('world_filter')==0:continue
 except Exception:pass
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh or not c.is_visible():continue
  mats=[c.get_material(i) for i in range(c.get_num_materials())]
  if isinstance(c,u.InstancedStaticMeshComponent):
   key=(mesh.get_path_name(),tuple(m.get_path_name() if m else '' for m in mats));batch=buckets.setdefault(key,dict(mesh=mesh,mats=mats,transforms=[]))
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,True);center=u.MathLibrary.transform_location(t,mesh.get_bounds().origin)
    if inside(center):batch['transforms'].append(t)
  elif isinstance(a,u.StaticMeshActor):
   o,e=a.get_actor_bounds(False)
   if not inside(o) or max(e.x,e.y)>3000:continue
   rec=dict(label=a.get_actor_label(),mesh=mesh,mats=mats,transform=a.get_actor_transform(),shadow=c.get_editor_property('cast_shadow'),custom=None)
   try:rec['custom']=c.get_editor_property('custom_primitive_data')
   except Exception:pass
   records.append(rec)
buckets={k:v for k,v in buckets.items() if v['transforms']}
for rec in records:
 for m in rec['mats']:
  if m:source_materials[m.get_path_name()]=m
material_audit=[];protected_assets={}
for path,m in source_materials.items():
 b=m;seen=set()
 while isinstance(b,u.MaterialInstance) and b.get_path_name() not in seen:seen.add(b.get_path_name());b=b.get_editor_property('parent')
 expressions=[]
 if b:
  for e in lib.get_material_expressions(b):
   row=dict(type=e.get_class().get_name())
   for k in ['parameter_name','default_value','r','constant']:
    try:row[k]=str(e.get_editor_property(k))
    except Exception:pass
   expressions.append(row)
 material_audit.append(dict(path=path,base=b.get_path_name() if b else None,shading=str(b.get_editor_property('shading_model')) if b else None,expressions=expressions))
 for p in [path,b.get_path_name() if b else path]:
  if p.startswith('/Game/'):
   file=R/'Content'/(p.split('.')[0][6:]+'.uasset')
   if file.exists():protected_assets[str(file)]=hashlib.sha256(file.read_bytes()).hexdigest()
(O/'source-materials.json').write_text(json.dumps(material_audit,indent=2));(O/'source-asset-hashes.json').write_text(json.dumps(protected_assets,indent=2))
def pack(t):
 p=t.translation;q=t.rotation;s=t.scale3d;return [[p.x,p.y,p.z],[q.x,q.y,q.z,q.w],[s.x,s.y,s.z]]
serial=[]
for rec in records:
 custom=[]
 if rec['custom'] is not None:
  try:custom=list(rec['custom'].get_editor_property('data'))
  except Exception:pass
 serial.append(dict(label=rec['label'],mesh=rec['mesh'].get_path_name(),mats=[m.get_path_name() if m else None for m in rec['mats']],transform=pack(rec['transform']),shadow=rec['shadow'],custom=custom))
inst=[dict(mesh=b['mesh'].get_path_name(),mats=[m.get_path_name() if m else None for m in b['mats']],transforms=[pack(t) for t in b['transforms']]) for b in buckets.values()]
texts=[]
for a in sc.get_all_level_actors():
 if isinstance(a,u.TextRenderActor) and inside(a.get_actor_location()) and not a.actor_has_tag('Reality') and a.text_render.is_visible():
  c=a.text_render;color=c.get_editor_property('text_render_color');texts.append(dict(label=a.get_actor_label(),transform=pack(a.get_actor_transform()),text=str(c.get_editor_property('text')),size=c.get_editor_property('world_size'),color=[color.r,color.g,color.b,color.a],material=c.get_material(0).get_path_name() if c.get_material(0) else None))
(O/'street-snapshot.json').write_text(json.dumps(dict(records=serial,buckets=inst,texts=texts),ensure_ascii=False));u.log('SOFT_LIGHTING_SNAPSHOT_OK')
