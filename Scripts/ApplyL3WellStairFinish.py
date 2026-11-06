import unreal as u,json,ast,hashlib,shutil,re
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WellStairFinish';BASE='/Game/Art/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not (O/'report.json').exists()
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};snap=instances_snapshot(actors);mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeWellStairFinish.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['Content/Art/L1','Content/Art/L2','Content/WaterMirrorTown/Levels'] for p in (R/folder).rglob('*') if p.is_file() and p!=mp}
source=Path('C:/Users/tiany/Downloads/Well_color/Well_color.png');raw=O/'Originals/Well_color.png';raw.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,raw)
t=u.AssetImportTask();t.filename=str(raw);t.destination_path=BASE+'/Textures';t.destination_name='T_Well_Color';t.automated=True;t.replace_existing=True;t.save=True;tools.import_asset_tasks([t]);tex=load(BASE+'/Textures/T_Well_Color');tex.set_editor_property('srgb',True);assert ae.save_loaded_asset(tex)
m=load(BASE+'/Materials/MI_DeliveredWellTextured') if ae.does_asset_exist(BASE+'/Materials/MI_DeliveredWellTextured') else tools.create_asset('MI_DeliveredWellTextured',BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(m,load('/Game/Art/L3/ColorStyle/M_L3PaintedStructure'));lib.set_material_instance_texture_parameter_value(m,'BaseTexture',tex);lib.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(.94,.91,.85,1));lib.update_material_instance(m);assert ae.save_loaded_asset(m)
cream=load('/Game/Art/L2/CloudRendering/M_CreamCloud');assert not any(isinstance(e,u.MaterialExpressionTextureSample) for e in lib.get_material_expressions(cream))
report=json.loads((R/'SourceArt/L3/DeliveredPack20261106/import-report.json').read_text('utf8'));meshes=[];stairs=set();wells=set()
for row in report['meshes']:
 if row['kind'] not in ['Well','Stairs']:continue
 mesh=load(row['path']);mat=cream if row['kind']=='Stairs' else m
 for i in range(len(mesh.static_materials)):mesh.set_material(i,mat)
 assert ae.save_loaded_asset(mesh);meshes.append(dict(mesh=mesh.get_path_name(),material=mat.get_path_name()));(stairs if row['kind']=='Stairs' else wells).add(mesh.get_path_name())
changed=[]
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh:continue
  path=c.static_mesh.get_path_name();mat=cream if path in stairs else m if path in wells else None
  if not mat:continue
  old=before[a.get_name()].get('materials')
  for i in range(c.get_num_materials()):c.set_material(i,mat)
  changed.append(dict(actor=a.get_name(),label=a.get_actor_label(),component=c.get_name(),kind='Stairs' if path in stairs else 'Well',material=mat.get_path_name()))
assert sum(x['kind']=='Well' for x in changed)==16 and sum(x['kind']=='Stairs' for x in changed)==2,changed
for a in actors:
 now=fullsig(a)
 if 'materials' in before[a.get_name()]:now['materials']=before[a.get_name()]['materials']
 if any(x['actor']==a.get_name() for x in changed):
  if 'NO_COLLISION' in now.get('collision_mode',''):now['profile']=before[a.get_name()]['profile']
  for c,bc in zip(now['components'],before[a.get_name()]['components']):
   if 'NO_COLLISION' in c['collision']:c['profile']=bc['profile']
 if now!=before[a.get_name()]:
  (O/'difference.json').write_text(json.dumps(dict(label=a.get_actor_label(),before=before[a.get_name()],after=now),indent=2),encoding='utf8')
  raise AssertionError(a.get_actor_label())
assert instances_snapshot(actors)==snap;assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');(O/'report.json').write_text(json.dumps(dict(changed=changed,mesh_defaults=meshes,well_texture_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),well_texture=tex.get_path_name(),stair_material=cream.get_path_name(),normal_texture_nodes=0,normal_texture_connection=False,geometry_collision_interactions_unchanged=True,instance_layout_unchanged=True,L1_L2_unchanged=True),ensure_ascii=False,indent=2),encoding='utf8');u.log('L3_WELL_STAIR_FINISH_OK')
