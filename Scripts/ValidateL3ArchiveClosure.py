import ast,json,re
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveClosure'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'helpers','exec'))
actors=list(u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors());byname={a.get_name():a for a in actors}
def norm(v):return re.sub(r'0x[0-9a-fA-F]+','ADDRESS',json.dumps(v,sort_keys=True))
before=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
changed=[n for n,v in before.items() if n not in byname or norm(sig(byname[n]))!=norm(v)]
assert not changed,changed
new=[a for a in actors if a.actor_has_tag('L3_ArchiveClosure')]
assert len(new)==41
assert all(not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in new)
assert all(all(a.static_mesh_component.get_material(i) for i in range(a.static_mesh_component.get_num_materials())) for a in new)
report=dict(saved_map_readback=True,original_actors_verified=len(before),changed_gameplay=[],new_visuals=len(new),no_new_collision=True)
(OUT/'readback-audit.json').write_text(json.dumps(report,indent=2))
u.log('ARCHIVE_CLOSURE_READBACK_OK')
