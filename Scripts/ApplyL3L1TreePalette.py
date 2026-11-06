"""Reuse main L1's three-band foliage palette in L3; preserve all instance transforms and gameplay."""
import unreal as u,json,ast,re,hashlib,shutil,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/L1TreePalette';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not (O/'apply-report.json').exists()
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
def instances_snapshot(actors):
 rows={}
 for a in actors:
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   values=[]
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,False);p=t.translation;q=t.rotation;s=t.scale3d;values.append([round(x,4) for x in [p.x,p.y,p.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z]])
   rows[a.get_name()+':'+c.get_name()]=dict(mesh=c.static_mesh.get_path_name() if c.static_mesh else None,count=len(values),sha256=hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest())
 return rows
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};snap=instances_snapshot(actors);(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');(O/'instance-layout-before.json').write_text(json.dumps(snap,indent=2))
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeL1TreePalette.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup);protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp}
source=json.loads((O/'main-source.json').read_text());assert all(hashlib.sha256((R/r['path']).read_bytes()).hexdigest()==r['main_sha256'] for r in source['materials'])
palettes={'SM_CommonTree_1':'Sage','SM_CommonTree_2':'CoolGreen','SM_CommonTree_3':'Olive'};mats={k:load('/Game/Art/L1/Materials/NatureCel/WarmPalette/MI_Tree_'+v) for k,v in palettes.items()};bark=load('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree')
def materials(mesh,old):
 result=[]
 for i,slot in enumerate(mesh.static_materials):
  name=str(slot.get_editor_property('imported_material_slot_name'));result.append(mats[mesh.get_name()] if name.startswith('Leaves') else bark if name.startswith('Bark') else old[i])
 return result
changedactors=set();changed=[]
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh or mesh.get_name() not in palettes:continue
  old=[c.get_material(i) for i in range(c.get_num_materials())];new=materials(mesh,old)
  for i,m in enumerate(new):c.set_material(i,m)
  changedactors.add(a.get_name());changed.append(dict(actor=a.get_name(),component=c.get_name(),mesh=mesh.get_path_name(),palette=palettes[mesh.get_name()],instances=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1,before=[m.get_path_name() for m in old],after=[m.get_path_name() for m in new]))
assert sum(x['instances'] for x in changed)==62 and len(changed)==6
rules=[]
for world in [0,1]:
 path='/Game/Art/L3/Environment/PCG_L3_L2Environment_'+str(world);g=load(path);file=R/'Content'/(path[6:]+'.uasset');copy=R/'Saved/Backups/L1TreePalette'/file.name;copy.parent.mkdir(parents=True,exist_ok=True);assert not copy.exists() or copy.read_bytes()==file.read_bytes();shutil.copy2(file,copy)
 for node in g.nodes:
  settings=node.get_settings()
  if not isinstance(settings,u.PCGStaticMeshSpawnerSettings):continue
  selector=settings.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'));dirty=False
  for entry in entries:
   d=entry.get_editor_property('descriptor');mesh=d.get_editor_property('static_mesh')
   if not mesh or mesh.get_name() not in palettes:continue
   old=list(d.get_editor_property('override_materials'));new=materials(mesh,old);d.set_editor_property('override_materials',new);entry.set_editor_property('descriptor',d);dirty=True;rules.append(dict(graph=path,node=node.get_name(),mesh=mesh.get_path_name(),materials=[m.get_path_name() for m in new]))
  if dirty:selector.set_editor_property('mesh_entries',entries)
 assert ae.save_loaded_asset(g)
assert len(rules)==6;assert instances_snapshot(actors)==snap
for a in actors:
 now=fullsig(a);old=before[a.get_name()]
 if a.get_name() in changedactors:now['materials']=old.get('materials',[])
 assert norm(now)==norm(old),a.get_name()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert all(hashlib.sha256((R/r['path']).read_bytes()).hexdigest()==r['main_sha256'] for r in source['materials']);assert ed.save_current_level()
(O/'apply-report.json').write_text(json.dumps(dict(main_commit=source['commit'],trees=62,components=changed,pcg_rules=rules,palette_counts=dict(collections.Counter({palettes[k]:sum(r['instances'] for r in changed if r['mesh'].split('.')[-1]==k) for k in palettes})),all_transforms_and_instance_counts_unchanged=True,all_collision_and_interaction_unchanged=True,other_maps_unchanged=True,main_L1_shared_materials_unchanged=True,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2),encoding='utf8');u.log('L1_TREE_PALETTE_APPLY_OK')
