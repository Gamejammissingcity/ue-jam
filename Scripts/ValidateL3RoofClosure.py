import unreal as u,json,ast
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/RoofClosure'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<scene signature>','exec'))
def canonical(v):
 if isinstance(v,float):return round(v,4)
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v
actors=list(sc.get_all_level_actors());byname={a.get_name():a for a in actors};bylabel={a.get_actor_label():a for a in actors}
before=json.loads((OUT/'protected-before.json').read_text());assert len(actors)==len(before)+38
for name,state in before.items():assert canonical(signature(byname[name]))==canonical(state),name
report=json.loads((OUT/'report.json').read_text());meshes={}
for row in report['repairs']:
 a=bylabel[row['actor']];old=bylabel[row['source_actor']];c=a.static_mesh_component
 assert c.is_visible() and not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 assert c.static_mesh.get_path_name()==row['mesh'];props=c.get_material(0).get_editor_property('base_property_overrides');assert props.get_editor_property('override_two_sided') and props.get_editor_property('two_sided')
 delta=a.get_actor_location()-old.get_actor_location();assert max(abs(delta.x),abs(delta.y),abs(delta.z))<.001
 delta=a.get_actor_scale3d()-old.get_actor_scale3d();assert max(abs(delta.x),abs(delta.y),abs(delta.z))<.001
 meshes[c.static_mesh.get_path_name()]=c.static_mesh
hidden=json.loads((ROOT/'SourceArt/L3/PlaceholderCleanup/report.json').read_text())
assert all(not byname[r['object']].get_component_by_class(u.StaticMeshComponent).is_visible() for r in hidden['hidden'])
dest=OUT/'ImportedMeshAudit';dest.mkdir(exist_ok=True)
for m in meshes.values():
 t=u.AssetExportTask();t.object=m;t.exporter=u.StaticMeshExporterOBJ();t.filename=str(dest/(m.get_name()+'.obj'));t.automated=True;t.prompt=False;t.replace_identical=True;assert u.Exporter.run_asset_export_task(t)
(OUT/'readback.json').write_text(json.dumps(dict(original_actors_verified=len(before),new_actors=38,actor_count=len(actors),original_collision_and_interactions_unchanged=True,all_new_components_no_collision=True,matched_building_transforms=True,two_sided_materials=True,hidden_placeholders_preserved=66,imported_meshes_exported=len(meshes)),indent=2))
u.log('L3_ROOF_READBACK_OK')
