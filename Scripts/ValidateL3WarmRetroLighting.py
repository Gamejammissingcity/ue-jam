import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WarmRetroLighting';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors};before=json.loads((O/'protected-before.json').read_text('utf8'));report=json.loads((O/'apply-report.json').read_text())
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',)),('ApplyL3L1TreePalette.py',('instances_snapshot',)),('ApplyL3WarmRetroLighting.py',('light_settings',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
assert len(actors)==len(before)
for name,old in before.items():
 a=by[name];fullsig(a);assert canonical(json.loads(norm(fullsig(a))))==canonical(json.loads(norm(old))),name
snap=instances_snapshot(actors);assert snap==json.loads((O/'instance-layout-before.json').read_text());assert light_settings(actors)==report['lights_after'];director=next(a for a in actors if isinstance(a,u.WML3MazeDirector))
for p,v in report['runtime_settings'].items():assert abs(director.get_editor_property(p)-v)<.001
assert len([a for a in actors if isinstance(a,(u.DirectionalLight,u.SkyLight))])==2
(O/'validation.json').write_text(json.dumps(dict(original_actors_preserved=len(before),preserved_instances=sum(r['count'] for r in snap.values()),lights=light_settings(actors),runtime_settings=report['runtime_settings'],all_geometry_materials_collision_and_interactions_preserved=True,light_count=2,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('WARM_RETRO_LIGHTING_READBACK_OK')
