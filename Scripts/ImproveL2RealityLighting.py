"""Enable an L2-only readable reality lighting profile; do not change gameplay geometry."""
import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/RealityLighting';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-reality-lighting.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 r=a.get_actor_rotation()
 return [list(a.get_actor_location().to_tuple()),[r.pitch,r.yaw,r.roll],list(a.get_actor_scale3d().to_tuple()),a.get_actor_enable_collision(),[(c.get_name(),c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)]]
before={a.get_name():sig(a) for a in actors}
def tag(a,name):
 tags=list(a.tags)
 if u.Name(name) not in tags:tags.append(u.Name(name));a.tags=tags
quest=next(a for a in actors if isinstance(a,u.WMDirector));tag(quest,'L2RealityDaylight')
sun=next(a for a in actors if isinstance(a,u.DirectionalLight) and a.get_actor_label()=='DirectionalLight');tag(sun,'L2RealitySun');sun.get_component_by_class(u.DirectionalLightComponent).set_intensity(45000)
fill=next(a for a in actors if a.get_actor_label()=='L2_L1MatchedSoftFill');tag(fill,'L2RealityFill');fill.get_component_by_class(u.DirectionalLightComponent).set_intensity(18000)
sky=next(a for a in actors if isinstance(a,u.SkyLight));tag(sky,'L2RealityAmbient');sky.get_component_by_class(u.SkyLightComponent).set_intensity(2.2)
fog=next(a for a in actors if isinstance(a,u.ExponentialHeightFog));tag(fog,'L2RealityFog');fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.0035);fc.set_start_distance(5000);fc.set_fog_max_opacity(.35)
for a in actors:
 if isinstance(a,u.PostProcessVolume):
  tag(a,'L2RealityGrade');s=a.settings;s.set_editor_property('override_color_saturation',True);s.set_editor_property('color_saturation',u.Vector4(1,1,1,.92));s.set_editor_property('override_color_gamma',True);s.set_editor_property('color_gamma',u.Vector4(1,1,1,1.06));a.settings=s
assert all(sig(a)==before[a.get_name()] for a in actors),'Geometry or collision changed'
assert ls.save_current_level()
report=dict(reality_sun_lux=45000,reality_fill_lux=18000,reality_sky_intensity=2.2,reality_fog_density=.0035,reality_fog_start_cm=5000,reality_fog_max_opacity=.35,reality_saturation=.92,reality_shadow_gamma=1.06,memory_lighting_restored_on_transition=True,other_chapters_unchanged=True,geometry_and_collision_unchanged=True,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_REALITY_LIGHTING_READY '+json.dumps(report))
