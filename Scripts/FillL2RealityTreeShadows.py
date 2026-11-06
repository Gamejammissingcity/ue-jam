import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for a in list(sub.get_all_level_actors()):
 if a.actor_has_tag('L2RealitySideFill'):sub.destroy_actor(a)
records=[]
for name,pos,target in [('East',(1700,-1300,1300),(-500,-1300,450)),('West',(-3000,-500,1400),(-500,-1000,450))]:
 location=u.Vector(*pos);rotation=u.MathLibrary.find_look_at_rotation(location,u.Vector(*target))
 a=sub.spawn_actor_from_class(u.RectLight,location,rotation);a.set_actor_label('L2Reality_SoftSideFill_'+name);a.tags=[u.Name('L2RealitySideFill'),u.Name('Reality'),u.Name('NoCollision')];a.set_folder_path('L2/Lighting/RealityReadability');a.set_actor_enable_collision(False)
 c=a.get_component_by_class(u.RectLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(6000000);c.set_light_color(u.LinearColor(1,.96,.89,1));c.set_cast_shadows(False);c.set_editor_property('attenuation_radius',10000);c.set_editor_property('source_width',2000);c.set_editor_property('source_height',1400)
 records.append(dict(name=name,position=pos,look_at=target,lumens=6000000))
assert ls.save_current_level()
p=root/'SourceArt/L2/RealityLighting/report.json';report=json.loads(p.read_text());report['reality_only_soft_side_fills']=records;p.write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_REALITY_SIDE_FILLS_OK')
