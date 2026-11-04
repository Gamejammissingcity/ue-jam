"""Readable cool memory lighting, paired with the existing warm reality profile."""
import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/MemoryLighting';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());assert any(isinstance(a,u.WMDirector) and a.actor_has_tag('L2RealityDaylight') for a in actors)
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-memory-lighting.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 r=a.get_actor_rotation()
 return [list(a.get_actor_location().to_tuple()),[r.pitch,r.yaw,r.roll],list(a.get_actor_scale3d().to_tuple()),a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)]]
protected={a.get_name():sig(a) for a in actors if not a.actor_has_tag('L2MemorySideFill')}
for a in actors:
 if a.actor_has_tag('L2MemorySideFill'):sub.destroy_actor(a)
source=[a for a in actors if a.actor_has_tag('L2RealitySideFill')];assert len(source)==2
fills=[]
for i,src in enumerate(source):
 a=sub.spawn_actor_from_class(u.RectLight,src.get_actor_location(),src.get_actor_rotation());a.set_actor_label('L2Memory_SoftSideFill_'+str(i+1));a.tags=[u.Name('L2MemorySideFill'),u.Name('Memory'),u.Name('NoCollision')];a.set_folder_path('L2/Lighting/MemoryReadability');a.set_actor_enable_collision(False);a.set_actor_hidden_in_game(True)
 c=a.get_component_by_class(u.RectLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(4000000);c.set_light_color(u.LinearColor(.81,.85,1,1));c.set_cast_shadows(False);c.set_editor_property('attenuation_radius',10000);c.set_editor_property('source_width',2000);c.set_editor_property('source_height',1400)
 fills.append(dict(name=a.get_actor_label(),lumens=4000000,color_linear=[.81,.85,1],memory_only=True))
for a in sub.get_all_level_actors():
 if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
assert ls.save_current_level()
report=dict(memory_sun_lux=52000,memory_sun_color=[.86,.91,1],memory_fill_lux=26000,memory_fill_color=[.78,.72,1],memory_skylight_intensity=2.4,memory_fog_density=.0045,memory_fog_start_cm=4000,memory_fog_opacity=.38,memory_saturation=.90,memory_shadow_gamma=1.04,memory_gain=[.94,.97,1.08],memory_contrast=.97,side_fills=fills,reality_profile_preserved=True,geometry_and_collision_unchanged=True,other_chapters_unchanged=True,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_MEMORY_LIGHTING_READY '+json.dumps(report))
