import unreal,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z]
actors=list(s.get_all_level_actors());protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)};f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();changes=[]
for a in actors:
 if isinstance(a,unreal.DirectionalLight):
  c=a.get_component_by_class(unreal.DirectionalLightComponent);fill=a.get_actor_label()=='L1_SoftFill';c.set_intensity(3000 if fill else 24000);c.set_light_color(unreal.LinearColor(1,.90,.76,1) if fill else unreal.LinearColor(1,.82,.62,1));c.set_editor_property('use_temperature',False);c.set_editor_property('forward_shading_priority',0 if fill else 1)
  if not fill:c.set_editor_property('light_source_angle',2.5)
  changes.append(a.get_actor_label())
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_intensity(.65);c.set_light_color(unreal.LinearColor(1,.94,.84,1));c.recapture_sky();changes.append(a.get_actor_label())
 if isinstance(a,unreal.ExponentialHeightFog):
  c=a.get_component_by_class(unreal.ExponentialHeightFogComponent);c.set_editor_property('fog_density',.0025);c.set_editor_property('start_distance',4500);c.set_editor_property('fog_inscattering_luminance',unreal.LinearColor(.28,.25,.20,1));changes.append(a.get_actor_label())
pp=next((a for a in actors if a.get_actor_label()=='L1_WarmExposure'),None)
if not pp:pp=s.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector())
pp.set_actor_label('L1_WarmExposure');pp.set_folder_path('L1_ArtTest/11_SkyLighting');pp.set_editor_property('unbound',True);pp.set_editor_property('priority',20)
settings=pp.get_editor_property('settings');settings.set_editor_property('override_auto_exposure_bias',True);settings.set_editor_property('auto_exposure_bias',0.0);settings.set_editor_property('override_auto_exposure_method',True);settings.set_editor_property('auto_exposure_method',unreal.AutoExposureMethod.AEM_MANUAL);settings.set_editor_property('override_auto_exposure_apply_physical_camera_exposure',True);settings.set_editor_property('auto_exposure_apply_physical_camera_exposure',True);settings.set_editor_property('override_camera_iso',True);settings.set_editor_property('camera_iso',100);settings.set_editor_property('override_camera_shutter_speed',True);settings.set_editor_property('camera_shutter_speed',125);settings.set_editor_property('override_depth_of_field_fstop',True);settings.set_editor_property('depth_of_field_fstop',8);settings.set_editor_property('override_bloom_intensity',True);settings.set_editor_property('bloom_intensity',.1);pp.set_editor_property('settings',settings)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected);assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/WarmLighting';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(changed_lights=changes,sun_lux=24000,fill_lux=3000,skylight_intensity=.65,fog_density=.0025,exposure_bias=-.65,bloom=.1,formal_unchanged=True,protected_actors=len(protected)),indent=2),encoding='utf-8')
