"""L2 central courtyard daylight and broad local fill; retain physical exposure."""
import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_center_lighting.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]]+[a.get_actor_enable_collision()]
protected={a.get_name():sig(a) for a in actors if not isinstance(a,(u.Light,u.SkyLight))}
before=[]
for a in actors:
 if a.actor_has_tag('L2CenterLighting'):sub.destroy_actor(a)
sun=next(a for a in actors if isinstance(a,u.DirectionalLight) and a.get_actor_label()!='L2_L1MatchedSoftFill');c=sun.get_component_by_class(u.DirectionalLightComponent);before.append(dict(actor=sun.get_actor_label(),intensity=c.intensity,rotation=str(sun.get_actor_rotation())))
sun.set_actor_rotation(u.Rotator(pitch=-58,yaw=22,roll=0),False);c.set_intensity(30000);c.set_light_color(u.LinearColor(1,.94,.83,1));c.set_editor_property('light_source_angle',4.5)
fill=next(a for a in actors if a.get_actor_label()=='L2_L1MatchedSoftFill');fc=fill.get_component_by_class(u.DirectionalLightComponent);fc.set_intensity(4500);fc.set_light_color(u.LinearColor(.79,.88,1,1));fc.set_cast_shadows(False);fill.set_actor_rotation(u.Rotator(pitch=-45,yaw=-155,roll=0),False)
sky=next(a for a in actors if isinstance(a,u.SkyLight));sc=sky.get_component_by_class(u.SkyLightComponent);sc.set_intensity(1.05)
created=[]
for label,pos,power,size in [('Courtyard',(-850,-250,1900),2400000,(1450,1450)),('PharmacyFront',(-150,600,1450),1200000,(1100,1000))]:
 a=sub.spawn_actor_from_class(u.RectLight,u.Vector(*pos),u.Rotator(pitch=-90,yaw=0,roll=0));a.set_actor_label('L2Center_'+label);a.tags=[u.Name('L2CenterLighting')];a.set_folder_path('L2/Lighting/CentralFill');comp=a.get_component_by_class(u.RectLightComponent);comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_editor_property('intensity_units',u.LightUnits.LUMENS);comp.set_intensity(power);comp.set_light_color(u.LinearColor(1,.96,.87,1));comp.set_cast_shadows(False);comp.set_editor_property('attenuation_radius',4200);comp.set_editor_property('source_width',size[0]);comp.set_editor_property('source_height',size[1]);created.append(dict(label=label,position=pos,lumens=power,source_size_cm=size))
for a in actors:
 if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
assert ls.save_current_level()
(R/'Artifacts/L2-center-lighting-report.json').write_text(json.dumps(dict(before=before,sun_rotation=dict(pitch=-58,yaw=22),sun_lux=30000,fill_lux=4500,skylight_intensity=1.05,local_lights=created,exposure_unchanged=True,gameplay_unchanged=True),indent=2));u.log('L2_CENTER_LIGHTING_OK')
