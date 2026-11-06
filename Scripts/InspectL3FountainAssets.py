import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();o=r/'SourceArt/L3/FountainApply';o.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
rows=[]
for a in sc.get_all_level_actors():
 label=a.get_actor_label()
 if not any(k in label.lower() for k in ['fountain','喷泉']):continue
 c=a.get_component_by_class(u.StaticMeshComponent);p=a.get_actor_location();s=a.get_actor_scale3d();rot=a.get_actor_rotation();origin,ext=a.get_actor_bounds(False)
 rows.append(dict(label=label,type=a.get_class().get_name(),pos=[p.x,p.y,p.z],scale=[s.x,s.y,s.z],rotation=[rot.pitch,rot.yaw,rot.roll],bounds=[ext.x,ext.y,ext.z],mesh=c.static_mesh.get_path_name() if c and c.static_mesh else None,materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())] if c else [],tags=[str(t) for t in a.tags]))
(o/'inventory.json').write_text(json.dumps(rows,indent=2));u.log('FOUNTAIN_INVENTORY_OK')
