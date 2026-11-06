import unreal as u,json,ast,re,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WarmRetroLighting';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not (O/'apply-report.json').exists()
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
def light_settings(actors):
 result=[]
 for a in actors:
  if not isinstance(a,(u.DirectionalLight,u.SkyLight)):continue
  c=a.get_component_by_class(u.DirectionalLightComponent if isinstance(a,u.DirectionalLight) else u.SkyLightComponent);row=dict(actor=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),intensity=c.get_editor_property('intensity'),color=[c.get_editor_property('light_color').r,c.get_editor_property('light_color').g,c.get_editor_property('light_color').b],cast_shadows=c.get_editor_property('cast_shadows'))
  if isinstance(a,u.DirectionalLight):row.update(use_temperature=c.get_editor_property('use_temperature'),temperature=c.get_editor_property('temperature'))
  result.append(row)
 return result
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};layout=instances_snapshot(actors);lighting_before=light_settings(actors);(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');(O/'instance-layout-before.json').write_text(json.dumps(layout));(O/'lights-before.json').write_text(json.dumps(lighting_before,indent=2));mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeWarmRetroLighting.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup);protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp}
directors=[a for a in actors if isinstance(a,u.WML3MazeDirector)];assert len(directors)==1;settings=dict(reality_sun_temperature=4800.,memory_sun_temperature=5200.,reality_sky_intensity=1.5,memory_sky_intensity=1.)
for name,value in settings.items():directors[0].set_editor_property(name,value)
suns=[a for a in actors if isinstance(a,u.DirectionalLight)];skies=[a for a in actors if isinstance(a,u.SkyLight)];assert len(suns)==len(skies)==1
sun=suns[0].get_component_by_class(u.DirectionalLightComponent);sun.set_editor_property('use_temperature',True);sun.set_editor_property('temperature',4800.);sun.set_intensity(65000.);skies[0].get_component_by_class(u.SkyLightComponent).set_intensity(1.5)
assert all(norm(before[a.get_name()])==norm(fullsig(a)) for a in actors);assert instances_snapshot(actors)==layout;assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'apply-report.json').write_text(json.dumps(dict(lights_before=lighting_before,lights_after=light_settings(actors),runtime_settings=settings,runtime_main_intensities_unchanged=dict(Reality=65000,Memory=100000),original_actor_count=len(actors),all_geometry_collision_interactions_and_materials_preserved=True,all_instance_transforms_preserved=True,other_maps_unchanged=True,light_count_unchanged=True,postprocess_and_exposure_unchanged=True,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2),encoding='utf8');u.log('WARM_RETRO_LIGHTING_APPLY_OK')
