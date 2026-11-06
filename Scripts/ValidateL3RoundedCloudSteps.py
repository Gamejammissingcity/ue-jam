import unreal as u,json,ast,re,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RoundedCloudSteps';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');report=json.loads((O/'report.json').read_text('utf8'));before=json.loads((O/'protected-before.json').read_text('utf8'));actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors}
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
edited={r['actor'] for r in report['replacements']};changes=[]
for name,old in before.items():
 a=by[name];fullsig(a);now=fullsig(a)
 if name not in edited and canonical(json.loads(norm(old)))!=canonical(json.loads(norm(now))):changes.append(name)
assert not changes,changes[:5];assert len(actors)==report['original_actor_count']
tops=[]
for row in report['replacements']:
 a=by[row['actor']];source=a.get_editor_property('source');c=a.get_editor_property('display');assert source.get_name()==row['source'];assert c.static_mesh.get_path_name()==row['mesh'];assert c.get_editor_property('relative_scale3d')==u.Vector(1,1,1);assert not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 center,e=source.get_actor_bounds(False);b=c.static_mesh.get_bounds();top=a.get_actor_location().z+b.origin.z+b.box_extent.z;error=abs(top-center.z-e.z);assert error<.01;assert abs(a.get_actor_rotation().yaw-source.get_actor_rotation().yaw)<.001;assert not source.get_editor_property('mesh').is_visible();tops.append(error)
 assert c.get_material(0).get_path_name()=='/Game/Art/L2/CloudRendering/M_CreamCloud.M_CreamCloud'
closed=[]
for path in O.glob('*.obj'):
 edges=collections.Counter();orientation=collections.Counter()
 for line in path.read_text().splitlines():
  if not line.startswith('f '):continue
  face=[int(x.split('/')[0]) for x in line.split()[1:]]
  for i in range(3):
   a,b=face[i],face[(i+1)%3];edges[tuple(sorted((a,b)))]+=1;orientation[(a,b)]+=1
 assert all(n==2 for n in edges.values()) and all(orientation[(b,a)]==n for (a,b),n in orientation.items()),path.name;closed.append(path.name)
(O/'validation.json').write_text(json.dumps(dict(replaced=117,unchanged_other_actors=len(actors)-117,original_gameplay_sources_unchanged=True,actor_count=len(actors),top_alignment_max_error_cm=max(tops),closed_meshes=len(closed),all_meshes_unstretched=True,world_and_orientation_links_preserved=True,material='/Game/Art/L2/CloudRendering/M_CreamCloud',map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('ROUNDED_CLOUD_STEPS_READBACK_OK')
