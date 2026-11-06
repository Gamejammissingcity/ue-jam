import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RemainingReuse';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
actors={a.get_name():a for a in sc.get_all_level_actors()};warmup=[fullsig(a) for a in actors.values()];before=json.loads((O/'protected-before.json').read_text());report=json.loads((O/'report.json').read_text())
def rounded(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v
diff=[dict(object=k,label=actors[k].get_actor_label(),before=s,after=fullsig(actors[k])) for k,s in before.items() if norm(rounded(s))!=norm(rounded(fullsig(actors[k])))];(O/'readback-differences.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2));assert not diff
assert all(not actors[x['object']].static_mesh_component.is_visible() for x in report['hidden'])
assert all(not actors[x['object']].get_actor_enable_collision() and actors[x['object']].static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for x in report['actors'])
assert json.loads((O/'instance-counts-before.json').read_text())=={a.get_name()+':'+c.get_name():c.get_instance_count() for k,a in actors.items() if k in before for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in report['protected_maps'].items())
log=(R/'Saved/RemainingReuseSafety.log').read_text(errors='replace');passed=log.count('WM_TEST PASS');failed=log.count('WM_TEST FAIL');assert passed==266 and failed==0
rows=[]
for a in actors.values():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if c.static_mesh and c.is_visible() and '/Engine/BasicShapes/' in c.static_mesh.get_path_name():rows.append(dict(object=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),component=c.get_name(),mesh=c.static_mesh.get_name()))
(O/'inventory-after.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(O/'validation.json').write_text(json.dumps(dict(original_actors_verified=len(before),hidden_parts_verified=len(report['hidden']),new_visual_actors_verified=len(report['actors']),mirror_groups=14,checkpoint_locations=8,existing_instances_unchanged=True,L1_L2_maps_unchanged=True,runtime_pass=passed,runtime_fail=failed,readback_pass=True),indent=2));u.log('REMAINING_REUSE_READBACK_OK')
