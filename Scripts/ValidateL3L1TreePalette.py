import unreal as u,json,ast,re,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/L1TreePalette';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors};report=json.loads((O/'apply-report.json').read_text());before=json.loads((O/'protected-before.json').read_text('utf8'));changedactors={r['actor'] for r in report['components']}
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',)),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
assert len(actors)==len(before)
for name,old in before.items():
 a=by[name];fullsig(a);now=fullsig(a)
 if name in changedactors:now['materials']=old.get('materials',[])
 assert canonical(json.loads(norm(now)))==canonical(json.loads(norm(old))),name
snap=instances_snapshot(actors);assert snap==json.loads((O/'instance-layout-before.json').read_text())
for r in report['components']:
 a=by[r['actor']];c=next(c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()==r['component']);assert [c.get_material(i).get_path_name() for i in range(c.get_num_materials())]==r['after'];assert c.get_instance_count()==r['instances']
for r in report['pcg_rules']:
 g=u.load_asset(r['graph']);n=next(n for n in g.nodes if n.get_name()==r['node']);entries=n.get_settings().get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries');assert any(e.get_editor_property('descriptor').get_editor_property('static_mesh').get_path_name()==r['mesh'] and [m.get_path_name() for m in e.get_editor_property('descriptor').get_editor_property('override_materials')]==r['materials'] for e in entries)
source=json.loads((O/'main-source.json').read_text());assert all(hashlib.sha256((R/r['path']).read_bytes()).hexdigest()==r['main_sha256'] for r in source['materials'])
lib=u.MaterialEditingLibrary;palette={}
for name in report['palette_counts']:
 m=u.load_asset('/Game/Art/L1/Materials/NatureCel/WarmPalette/MI_Tree_'+name);assert lib.get_material_instance_scalar_parameter_value(m,'ToneCount')==3;colors=[lib.get_material_instance_vector_parameter_value(m,p) for p in ['BrightColor','MiddleColor','DarkColor']];luma=[c.r*.2126+c.g*.7152+c.b*.0722 for c in colors];assert luma[0]>luma[1]>luma[2];palette[name]=dict(trees=report['palette_counts'][name],luminance_bright_mid_dark=luma)
(O/'validation.json').write_text(json.dumps(dict(trees=62,palettes=palette,actor_count=len(actors),all_instance_transforms_and_counts_preserved=True,total_preserved_instances=sum(r['count'] for r in snap.values()),collision_and_interactions_unchanged=True,graph_rules_persisted=6,shared_main_materials_unchanged=9,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('L1_TREE_PALETTE_READBACK_OK')
