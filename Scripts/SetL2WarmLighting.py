import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/WarmLighting';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
changes=[]
for a in sub.get_all_level_actors():
 name=a.get_actor_label();c=a.get_component_by_class(u.LightComponent)
 if not c:continue
 if a.actor_has_tag('L2RealitySun'):
  c.set_editor_property('use_temperature',True);c.set_temperature(4300);c.set_light_color(u.LinearColor(1,1,1,1));changes.append(name)
 elif a.actor_has_tag('L2RealityFill'):c.set_intensity(8000);changes.append(name)
 elif a.actor_has_tag('L2RealitySideFill'):c.set_intensity(2800000);changes.append(name)
 elif name.startswith(('L2Art_InteriorFill','L2Interior_WarmFill')):
  c.set_editor_property('use_temperature',True);c.set_temperature(3200);c.set_light_color(u.LinearColor(1,1,1,1));changes.append(name)
assert len(changes)==8,changes
assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(sun_kelvin=4300,interior_kelvin=3200,reality_fill_lux=8000,reality_side_lumens=2800000,actors=changes),indent=2));u.log('L2_WARM_LIGHTING_OK')
