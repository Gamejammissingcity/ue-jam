import unreal as u,json
from pathlib import Path
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');checked=0
for a in sub.get_all_level_actors():
 c=a.get_component_by_class(u.LightComponent)
 if not c:continue
 n=a.get_actor_label()
 if a.actor_has_tag('L2RealitySun'):assert c.get_editor_property('use_temperature') and abs(c.temperature-4300)<1;checked+=1
 elif a.actor_has_tag('L2RealityFill'):assert abs(c.intensity-8000)<1;checked+=1
 elif a.actor_has_tag('L2RealitySideFill'):assert abs(c.intensity-2800000)<1;checked+=1
 elif n.startswith(('L2Art_InteriorFill','L2Interior_WarmFill')):assert c.get_editor_property('use_temperature') and abs(c.temperature-3200)<1;checked+=1
assert checked==8
(Path(u.Paths.project_dir())/'SourceArt/L2/WarmLighting/verification.json').write_text(json.dumps(dict(reload_verified=True,lights=checked)));u.log('L2_WARM_VERIFY_OK')
