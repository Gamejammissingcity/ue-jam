import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/RetroSunFill';out.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
aa=list(sc.get_all_level_actors())
def shape(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(v,4) for v in [*p.to_tuple(),q.pitch,q.yaw,q.roll,*s.to_tuple()]]+[a.get_actor_enable_collision()]
def light(c):
 color=c.get_light_color();return dict(intensity=c.intensity,use_temperature=c.get_editor_property('use_temperature'),temperature=c.temperature,color=[color.r,color.g,color.b,color.a])
geometry={a.get_name():shape(a) for a in aa};untouched={};changes=[]
for a in aa:
 c=a.get_component_by_class(u.LightComponent)
 if not c:continue
 old=light(c)
 if a.actor_has_tag('L2RealitySun'):c.set_editor_property('use_temperature',True);c.set_temperature(4300)
 elif a.actor_has_tag('L2RealityFill'):c.set_intensity(8000)
 elif a.actor_has_tag('L2RealitySideFill'):c.set_intensity(2800000)
 else:untouched[a.get_name()]=old;continue
 changes.append(dict(actor=a.get_actor_label(),before=old,after=light(c)))
assert len(changes)==4,changes
assert all(shape(a)==geometry[a.get_name()] for a in aa)
assert all(light(a.get_component_by_class(u.LightComponent))==untouched[a.get_name()] for a in aa if a.get_name() in untouched)
assert ed.save_current_level();assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sc.get_all_level_actors())
for rec in changes:
 a=next(a for a in aa if a.get_actor_label()==rec['actor']);assert light(a.get_component_by_class(u.LightComponent))==rec['after']
assert all(light(a.get_component_by_class(u.LightComponent))==untouched[a.get_name()] for a in aa if a.get_name() in untouched)
(out/'report.json').write_text(json.dumps(dict(changes=changes,interior_and_memory_lights_unchanged=True,sun_intensity_unchanged=True,geometry_unchanged=True,reload_verified=True),indent=2));u.log('L2_RETRO_SUN_FILL_OK')
