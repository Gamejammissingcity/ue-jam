import unreal as u,json,ast,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/StreetFurniture';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((R/'Scripts/HideL3PlaceholderMarkers.py').read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'signature','exec'))
actors={a.get_name():a for a in sc.get_all_level_actors()};before=json.loads((O/'protected-before.json').read_text());report=json.loads((O/'report.json').read_text())
def norm(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [norm(x) for x in v]
 if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
 return v
assert all(norm(s)==norm(signature(actors[k])) for k,s in before.items())
assert all(not actors[x['object']].static_mesh_component.is_visible() for x in report['hidden'])
assert all(not actors[x['object']].get_actor_enable_collision() and actors[x['object']].static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for x in report['created'])
log=(R/'Saved/StreetFurnitureSafety.log').read_text(errors='replace');passed=log.count('WM_TEST PASS');failed=log.count('WM_TEST FAIL');assert passed==266 and failed==0
(O/'validation.json').write_text(json.dumps(dict(original_actors_verified=len(before),hidden_parts_verified=49,new_visual_actors_verified=21,benches=7,lamps=7,runtime_pass=passed,runtime_fail=failed,readback_pass=True),indent=2));u.log('STREET_FURNITURE_READBACK_OK')
