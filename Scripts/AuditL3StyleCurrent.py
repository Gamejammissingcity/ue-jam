import unreal as u,json
from pathlib import Path
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');d={'lights':[],'postprocess':[],'directors':[]}
for a in sc.get_all_level_actors():
 if isinstance(a,(u.DirectionalLight,u.SkyLight)):
  c=a.get_component_by_class(u.DirectionalLightComponent if isinstance(a,u.DirectionalLight) else u.SkyLightComponent);x=dict(name=a.get_actor_label(),intensity=c.intensity)
  if isinstance(a,u.DirectionalLight):x.update(kelvin=c.temperature,use_temperature=c.get_editor_property('use_temperature'))
  d['lights'].append(x)
 if isinstance(a,u.WML3MazeDirector):d['runtime']={k:a.get_editor_property(k) for k in ['reality_sun_temperature','memory_sun_temperature','reality_sky_intensity','memory_sky_intensity']}
 if isinstance(a,u.PostProcessVolume):
  s=a.settings;d['postprocess'].append(dict(name=a.get_actor_label(),priority=a.priority,enabled=a.enabled,saturation=str(s.color_saturation),exposure_bias=s.auto_exposure_bias))
Path('C:/Users/tiany/ue-gj/Artifacts/L3-style-current-audit.json').write_text(json.dumps(d,indent=2));u.log('L3_STYLE_CURRENT_AUDIT_OK')
