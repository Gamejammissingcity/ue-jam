import unreal as u,json
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/RoofClosure';OUT.mkdir(parents=True,exist_ok=True);(OUT/'MeshAudit').mkdir(exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
manifest=json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text())
labels={'L3Reuse_'+n for n in manifest['buildings']}
rows=[];meshes={}
for a in sc.get_all_level_actors():
 c=a.get_component_by_class(u.StaticMeshComponent)
 if not c or not c.static_mesh or not c.is_visible():continue
 label=a.get_actor_label()
 if not (label in labels or label.startswith('L3Variety_') or label.startswith('L3Reuse_M_RoofBuilding_') or label.startswith('L3ArchiveClosure_')):continue
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();o,e=a.get_actor_bounds(False)
 rows.append(dict(name=a.get_name(),label=label,mesh=c.static_mesh.get_path_name(),pos=[p.x,p.y,p.z],rotation=[r.pitch,r.yaw,r.roll],scale=[s.x,s.y,s.z],bounds=dict(origin=[o.x,o.y,o.z],extent=[e.x,e.y,e.z]),tags=[str(t) for t in a.tags],materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]))
 meshes[c.static_mesh.get_path_name()]=c.static_mesh
exports=[]
for path,m in meshes.items():
 fn=OUT/'MeshAudit'/(m.get_name()+'.obj')
 task=u.AssetExportTask();task.object=m;task.exporter=u.StaticMeshExporterOBJ();task.filename=str(fn);task.automated=True;task.prompt=False;task.replace_identical=True
 ok=u.Exporter.run_asset_export_task(task);exports.append(dict(mesh=path,file=str(fn),ok=ok))
(OUT/'inventory.json').write_text(json.dumps(dict(actors=rows,exports=exports),ensure_ascii=False,indent=2));u.log('L3_ROOF_INVENTORY_OK')
