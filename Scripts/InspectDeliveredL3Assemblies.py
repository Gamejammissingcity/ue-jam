import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);data=json.loads((O/'import-report.json').read_text('utf8'));exports=[]
for row in data['meshes']:
 if row['kind'] not in ['Fountain','Well']:continue
 m=u.load_asset(row['path']);p=O/(m.get_name()+'.obj');t=u.AssetExportTask();t.object=m;t.exporter=u.StaticMeshExporterOBJ();t.filename=str(p);t.automated=True;t.prompt=False;t.replace_identical=True;assert u.Exporter.run_asset_export_task(t);exports.append(dict(mesh=row['path'],file=p.name))
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');rows=[]
for a in sc.get_all_level_actors():
 label=a.get_actor_label();keys=['L3Art_M5','L3ReuseProps_M5','L3ArchiveInterior_ArchiveReturn','L3ArchiveInterior_M9','M5','Mirror','Fountain','Lever','StairA','StairB']
 if not any(k in label for k in keys) and not label.startswith('L3Signage_'):continue
 c=a.get_component_by_class(u.StaticMeshComponent);p=a.get_actor_location();o,e=a.get_actor_bounds(False)
 rows.append(dict(name=a.get_name(),label=label,type=a.get_class().get_name(),position=list(p.to_tuple()),bounds_center=list(o.to_tuple()),size=list((e*2).to_tuple()),visible=c.is_visible() if c else None,mesh=c.static_mesh.get_path_name() if c and c.static_mesh else None,tags=[str(t) for t in a.tags]))
(O/'assembly-inventory.json').write_text(json.dumps(dict(exports=exports,actors=rows),ensure_ascii=False,indent=2),encoding='utf8');u.log('DELIVERED_ASSEMBLY_INSPECT_OK')
