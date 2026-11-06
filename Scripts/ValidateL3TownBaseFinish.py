import unreal as u,json,ast,re,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/TownBaseFinish';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors};before=json.loads((O/'protected-before.json').read_text('utf8'));report=json.loads((O/'report.json').read_text('utf8'))
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
changed=[]
for name,b in before.items():
 a=by[name];fullsig(a)
 if canonical(json.loads(norm(fullsig(a))))!=canonical(json.loads(norm(b))):changed.append(name)
assert not changed,changed[:10];assert len(actors)==len(before)+2
new=[a for a in actors if isinstance(a,u.WML3TownBaseVisual)];assert len(new)==2;count=0;rows=[]
for a in new:
 source=a.get_editor_property('source');assert source and not source.static_mesh_component.is_visible();assert not a.get_actor_enable_collision();assert a.get_actor_scale3d()==u.Vector(1,1,1)
 p,e=source.get_actor_bounds(False);core=a.get_editor_property('core');s=core.get_world_scale();b=core.static_mesh.get_bounds();assert abs(b.box_extent.x*2*s.x-e.x*2)<.01 and abs(b.box_extent.y*2*s.y-e.y*2)<.01 and abs(b.box_extent.z*2*s.z-e.z*2)<.01
 assert a.get_actor_location()==p;world='Reality' if source.actor_has_tag('Reality') else 'Memory';assert a.actor_has_tag(world) and a.actor_has_tag('NoCollision')
 for c in a.get_components_by_class(u.StaticMeshComponent):
  assert c.static_mesh and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events')
  for i in range(c.get_num_materials()):assert c.get_material(i) and not any(x in c.get_material(i).get_path_name() for x in ['WorldGridMaterial','DefaultMaterial'])
  if isinstance(c,u.InstancedStaticMeshComponent):count+=c.get_instance_count()
 rows.append(dict(actor=a.get_name(),source=source.get_name(),world=world,core_size=[e.x*2,e.y*2,e.z*2],rock_instances=sum(c.get_instance_count() for c in a.get_components_by_class(u.InstancedStaticMeshComponent))))
assert count==168;originalinstances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors if a.get_name() in before for c in a.get_components_by_class(u.InstancedStaticMeshComponent)};assert originalinstances==report['existing_instances']
# The reused masonry source is a closed shell, including its underside.
edges=collections.Counter()
for line in (R/'SourceArt/L3/ReusableArt/SM_L3_ReusedCanalStone.obj').read_text().splitlines():
 if line.startswith('f '):
  f=[int(x.split('/')[0]) for x in line.split()[1:]]
  for i in range(len(f)):edges[tuple(sorted((f[i],f[(i+1)%len(f)])))]+=1
assert edges and all(n==2 for n in edges.values())
(O/'validation.json').write_text(json.dumps(dict(original_actors_unchanged=len(before),added_actors=2,rock_instances=168,original_instance_counts_unchanged=True,closed_core=True,source_bounds_preserved=True,all_cosmetics_no_collision=True,rows=rows,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('TOWN_BASE_FINISH_READBACK_OK')
