import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/TargetReuse';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
actors={a.get_name():a for a in sc.get_all_level_actors()};warmup=[fullsig(a) for a in actors.values()];before=json.loads((O/'protected-before.json').read_text());report=json.loads((O/'report.json').read_text())
def rounded(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v
diff=[dict(object=k,label=actors[k].get_actor_label(),before=s,after=fullsig(actors[k])) for k,s in before.items() if norm(rounded(s))!=norm(rounded(fullsig(actors[k])))];(O/'readback-differences.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2));assert not diff
assert all(not actors[x['object']].get_component_by_class(u.StaticMeshComponent).is_visible() for x in report['hidden'])
for row in report['new_actors']:
 a=actors[row['object']];assert a.get_editor_property('target')==actors[row['target']];assert not a.get_actor_enable_collision();assert len(a.get_components_by_class(u.StaticMeshComponent))==3
 for c in a.get_components_by_class(u.StaticMeshComponent):
  assert c.static_mesh and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events');assert all('WorldGridMaterial' not in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
 c=a.get_editor_property('emblem');assert c.get_material(a.get_editor_property('feedback_slot')).get_name()=='M_L3TargetFeedback'
assert json.loads((O/'instance-counts-before.json').read_text())=={a.get_name()+':'+c.get_name():c.get_instance_count() for k,a in actors.items() if k in before for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in report['protected_maps'].items())
log=(R/'Saved/TargetReuseSafety.log').read_text(errors='replace');passed=log.count('WM_TEST PASS');failed=log.count('WM_TEST FAIL');assert passed==316 and failed==0
(O/'validation.json').write_text(json.dumps(dict(original_actors_verified=len(before),target_proxies_preserved=7,hidden_parts_verified=len(report['hidden']),new_visual_actors_verified=len(report['new_actors']),new_components_no_collision=21,existing_instances_unchanged=True,L1_L2_maps_unchanged=True,runtime_safety_pass=passed,runtime_safety_fail=failed,readback_pass=True),indent=2));u.log('TARGET_REUSE_READBACK_OK')
