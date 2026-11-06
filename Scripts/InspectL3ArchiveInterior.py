import json
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveInterior';OUT.mkdir(parents=True,exist_ok=True)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 p=a.get_actor_location()
 if not(20200<=p.x<=23800 and 3000<=p.y<=5350 and 2100<=p.z<=3100):continue
 cs=[]
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  cs.append(dict(component=c.get_name(),mesh=m.get_path_name() if m else None,visible=c.get_editor_property('visible'),hidden=c.get_editor_property('hidden_in_game'),collision=str(c.get_collision_enabled()),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]))
 row=dict(name=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),folder=str(a.get_folder_path()),position=list(p.to_tuple()),scale=list(a.get_actor_scale3d().to_tuple()),components=cs)
 if isinstance(a,u.TextRenderActor):row['text']=str(a.text_render.get_editor_property('text'))
 rows.append(row)
(OUT/'inventory-before.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
u.log('ARCHIVE_INTERIOR_INSPECT_OK '+str(len(rows)))
