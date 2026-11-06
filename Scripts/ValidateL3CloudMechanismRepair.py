import unreal as u,json,ast,re,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/CloudMechanismRepair';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
def canonical(d):
 if isinstance(d,float):return round(d,3)
 if isinstance(d,list):return [canonical(x) for x in d]
 if isinstance(d,dict):return {k:canonical(v) for k,v in d.items()}
 return d
before=json.loads((O/'protected-before.json').read_text());actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors};changes=[]
for name,b in before.items():
 a=by[name];fullsig(a);v=fullsig(a)
 if canonical(json.loads(norm(b)))!=canonical(json.loads(norm(v))):changes.append(dict(name=name,keys=[k for k in b if canonical(b[k])!=canonical(v.get(k))]))
assert not changes,changes[:10]
visuals=[a for a in actors if isinstance(a,u.WML3CloudVisual)];assert len(visuals)==157
bad=[];cloudtops=[]
for a in visuals:
 source=a.get_editor_property('source');c=a.get_editor_property('display');assert source and c.static_mesh and not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 assert not source.get_component_by_class(u.StaticMeshComponent).is_visible()
 for i in range(c.get_num_materials()):
  m=c.get_material(i)
  if not m or any(s in m.get_path_name() for s in ['WorldGridMaterial','DefaultMaterial']):bad.append(a.get_name())
 if '/CloudSample/' in c.static_mesh.get_path_name():
  sourcecenter,e=source.get_actor_bounds(False);top=sourcecenter.z+e.z;scale=c.get_editor_property('relative_scale3d');visualtop=a.get_actor_location().z+30*scale.z;assert abs(top-visualtop)<.01,(source.get_name(),top,visualtop);cloudtops.append(dict(source=source.get_name(),top_error_cm=abs(top-visualtop)))
assert not bad
instances={a.get_name():{c.get_name():c.get_instance_count() for c in a.get_components_by_class(u.InstancedStaticMeshComponent)} for a in actors if a.get_components_by_class(u.InstancedStaticMeshComponent)}
(O/'validation.json').write_text(json.dumps(dict(original_actors_unchanged=len(before),replacement_count=len(visuals),cloud_tops_aligned=len(cloudtops),missing_default_materials=bad,instances=instances,cloud_alignment=cloudtops,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('CLOUD_MECHANISM_READBACK_OK')
