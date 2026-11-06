import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
report={'lights':[],'postprocess':[],'fog':[],'directors':[],'environment':[]}
for a in sub.get_all_level_actors():
 tags=[str(t) for t in a.tags];name=a.get_actor_label()
 if isinstance(a,u.Light) or isinstance(a,u.SkyLight):
  c=a.get_component_by_class(u.LightComponentBase)
  d=dict(name=name,type=a.get_class().get_name(),tags=tags,hidden=a.is_hidden_ed(),position=list(a.get_actor_location().to_tuple()))
  if c:
   for key in ('intensity','light_color','visible','cast_shadows'):
    try:d[key]=str(c.get_editor_property(key))
    except Exception:pass
  report['lights'].append(d)
 if isinstance(a,u.PostProcessVolume):
  s=a.settings;d=dict(name=name,tags=tags,enabled=a.enabled,blend_weight=a.blend_weight,priority=a.priority,unbound=a.unbound)
  for key in ('auto_exposure_method','auto_exposure_bias','auto_exposure_min_brightness','auto_exposure_max_brightness','override_auto_exposure_bias','override_auto_exposure_min_brightness','override_auto_exposure_max_brightness','color_saturation','color_gain','color_contrast','vignette_intensity'):
   try:d[key]=str(s.get_editor_property(key))
   except Exception:pass
  report['postprocess'].append(d)
 if isinstance(a,u.ExponentialHeightFog):
  c=a.get_component_by_class(u.ExponentialHeightFogComponent);report['fog'].append(dict(name=name,tags=tags,density=c.fog_density,start=c.start_distance,max_opacity=c.fog_max_opacity))
 if isinstance(a,u.WMDirector):report['directors'].append(dict(name=name,use_memory_look=a.get_editor_property('use_memory_look')))
 if 'PCG' in name or any(t in name.lower() for t in ('tree','forest','building','town')):report['environment'].append(dict(name=name,tags=tags))
(root/'Artifacts/L2-reality-lighting-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_REALITY_LIGHTING_AUDIT_OK '+json.dumps({k:v for k,v in report.items() if k!='environment'}))
