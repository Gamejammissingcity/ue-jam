"""Apply selected C water to every L3 mirror pool; alter no gameplay property."""
import unreal as u,ast,json,hashlib,shutil,re
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorApply';OUT.mkdir(parents=True,exist_ok=True)
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for filename,names in [('ApplyL3ReusableArt.py',('xyz','sig')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((ROOT/'Scripts'/filename).read_text(encoding='utf-8-sig'))
 exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'audit_helpers','exec'))
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
mirrors=[a for a in actors if isinstance(a,u.WML3Point) and a.get_editor_property('kind')==u.WMKind.MIRROR]
ids=[str(a.get_editor_property('id')) for a in mirrors];assert len(ids)==16 and len(set(ids))==16,ids
material=u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/MI_L3StylizedWater_Available');assert material
assert material.get_editor_property('parent').get_path_name().split('.')[0]=='/Game/Art/L3/WaterMirrorPrototype/Materials/M_C_StylizedOpaque'
lib=u.MaterialEditingLibrary
assert abs(lib.get_material_instance_scalar_parameter_value(material,'ExposureScale')-4096)<.01
assert lib.get_material_instance_scalar_parameter_value(material,'UseFixedTime')==0,'Animation is frozen'
targets={}
for node in mirrors:
 id=str(node.get_editor_property('id'));label='L3Art_'+id+'_Water';assert label in bylabel,label
 a=bylabel[label];c=a.get_component_by_class(u.StaticMeshComponent);assert c and c.static_mesh,label
 assert c.get_num_materials()==1 and c.get_editor_property('visible'),label
 assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,label
 targets[a.get_name()]=(node,a,c)
assert len(targets)==16
before={a.get_name():fullsig(a) for a in actors}
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap'
backup=ROOT/'Saved/L3WaterMirrorApply/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
assert not (OUT/'report.json').exists(),'Already applied; run validation instead'
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Backup differs; inspect before applying'
else:shutil.copy2(mapfile,backup)
other={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf-8')
def without_allowed_materials(name,d):
 d=dict(d)
 if name in targets:d.pop('materials',None)
 return d
records=[]
for name,(node,a,c) in targets.items():
 old=c.get_material(0).get_path_name();assert old!=material.get_path_name(),'Unexpected partially applied map'
 c.set_material(0,material)
 records.append(dict(id=str(node.get_editor_property('id')),actor=a.get_actor_label(),name=name,world=node.get_editor_property('world_filter'),location=xyz(a.get_actor_location()),old_material=old,new_material=material.get_path_name()))
changed=[a.get_actor_label() for a in actors if norm(without_allowed_materials(a.get_name(),fullsig(a)))!=norm(without_allowed_materials(a.get_name(),before[a.get_name()]))]
assert not changed,changed[:20]
material_changes=[a.get_name() for a in actors if norm(fullsig(a))!=norm(before[a.get_name()])]
assert set(material_changes)==set(targets),material_changes
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in other.items())
assert ed.save_current_level()
report=dict(map='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze',selected='C Stylized Opaque Unlit',material=material.get_path_name(),surface_count=len(records),original_actor_count=len(actors),changed_material_actors=records,original_gameplay_and_collision_unchanged=True,other_maps=other,before_map_sha256=hashlib.sha256(backup.read_bytes()).hexdigest(),after_map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest(),runtime_state_binding=False,note='Uses the selected available/base appearance consistently, matching the previous static surface behavior. State binding/transfer particles are a separate pass.')
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('L3_WATER_MATERIALS_APPLIED '+str(len(records)))
