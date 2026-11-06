import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ed=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');rows=[]
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if isinstance(a,u.TextRenderActor):
  c=a.text_render;p=a.get_actor_location();q=a.get_actor_rotation();rows.append(dict(name=a.get_name(),label=a.get_actor_label(),text=str(c.get_editor_property('text')),location=list(p.to_tuple()),rotation=[q.pitch,q.yaw,q.roll],scale=list(a.get_actor_scale3d().to_tuple()),size=c.get_editor_property('world_size'),tags=[str(x) for x in a.tags],visible=c.is_visible()))
(r/'SourceArt/L2/MechanismSigns/scene-before.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');u.log('L2_SIGNS_AUDITED')
