"""Reuse the actual latest L1 painted-sky asset and environment values in L2."""
import unreal as u,json,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
l1file=r/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap';l1hash=hashlib.sha256(l1file.read_bytes()).hexdigest()
assert ls.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
source=list(sub.get_all_level_actors())
sky=next(a for a in source if a.actor_has_tag('L1PaintedSky'))
sm=sky.get_component_by_class(u.StaticMeshComponent)
p=sky.get_actor_location();rot=sky.get_actor_rotation();scale=sky.get_actor_scale3d()
skydata=dict(mesh=sm.static_mesh.get_path_name(),materials=[sm.get_material(i).get_path_name() for i in range(sm.get_num_materials())],position=[p.x,p.y,p.z],rotation=[rot.pitch,rot.yaw,rot.roll],scale=[scale.x,scale.y,scale.z])
fog=next(a for a in source if isinstance(a,u.ExponentialHeightFog));fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fcolor=fc.get_editor_property('fog_inscattering_luminance')
fogdata={k:fc.get_editor_property(k) for k in ['fog_density','fog_height_falloff','start_distance']}
fogcolor=[fcolor.r,fcolor.g,fcolor.b,fcolor.a]
warm=next(a for a in source if a.get_actor_label()=='L1_WarmExposure')
settings=warm.get_editor_property('settings').copy()
source_lights=[]
for a in source:
 if not isinstance(a,(u.DirectionalLight,u.SkyLight)):continue
 c=a.get_component_by_class(u.DirectionalLightComponent) or a.get_component_by_class(u.SkyLightComponent)
 color=c.get_editor_property('light_color');rot=a.get_actor_rotation()
 record=dict(kind='sky' if isinstance(a,u.SkyLight) else ('fill' if a.get_actor_label()=='L1_SoftFill' else 'sun'),rotation=[rot.pitch,rot.yaw,rot.roll],color=[color.r,color.g,color.b,color.a],props={})
 names=['intensity','use_temperature','temperature','cast_shadows']
 names+=['source_type','cubemap','real_time_capture'] if isinstance(a,u.SkyLight) else ['atmosphere_sun_light','atmosphere_sun_light_index','forward_shading_priority','light_source_angle']
 for name in names:
  try:record['props'][name]=c.get_editor_property(name)
  except:pass
 source_lights.append(record)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for old in list(sub.get_all_level_actors()):
 if old.actor_has_tag('L2PaintedSky'):sub.destroy_actor(old)
actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return (tuple(round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]),a.get_actor_enable_collision(),tuple((c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)))
protected={a.get_name():sig(a) for a in actors if not isinstance(a,(u.DirectionalLight,u.SkyLight))}
for a in actors:
 if a.actor_has_tag('L2PaintedSky'):sub.destroy_actor(a)
target=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*skydata['position']),u.Rotator(pitch=skydata['rotation'][0],yaw=skydata['rotation'][1],roll=skydata['rotation'][2]))
target.set_actor_label('L2_PaintedSky_FromL1');target.set_folder_path('L2/EnvironmentExtension/Sky')
target.tags=[u.Name('L2PaintedSky'),u.Name('VisualOnly'),u.Name('NoCollision')]
target.set_actor_scale3d(u.Vector(*skydata['scale']));c=target.static_mesh_component;c.set_static_mesh(u.load_asset(skydata['mesh']))
for i,path in enumerate(skydata['materials']):c.set_material(i,u.load_asset(path))
c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');target.set_actor_enable_collision(False)
tfog=next(a for a in actors if isinstance(a,u.ExponentialHeightFog));c=tfog.get_component_by_class(u.ExponentialHeightFogComponent)
for k,v in fogdata.items():c.set_editor_property(k,v)
c.set_editor_property('fog_inscattering_luminance',u.LinearColor(r=fogcolor[0],g=fogcolor[1],b=fogcolor[2],a=fogcolor[3]))
for data in source_lights:
 if data['kind']=='sky':
  a=next(x for x in actors if isinstance(x,u.SkyLight));c=a.get_component_by_class(u.SkyLightComponent)
 elif data['kind']=='fill':
  a=next(x for x in actors if x.get_actor_label()=='L2_L1MatchedSoftFill');c=a.get_component_by_class(u.DirectionalLightComponent)
 else:
  a=next(x for x in actors if isinstance(x,u.DirectionalLight) and x.get_actor_label()!='L2_L1MatchedSoftFill');c=a.get_component_by_class(u.DirectionalLightComponent)
 color=data['color'];c.set_editor_property('light_color',u.Color(r=color[0],g=color[1],b=color[2],a=color[3]))
 for k,v in data['props'].items():c.set_editor_property(k,v)
 a.set_actor_rotation(u.Rotator(pitch=data['rotation'][0],yaw=data['rotation'][1],roll=data['rotation'][2]),False)
 # Specified cubemap needs no explicit recapture during synchronization.
pp=next(a for a in actors if a.get_actor_label()=='L2_L1MatchedWarmExposure')
pp.set_editor_property('settings',settings)
for a in actors:
 if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
assert c is not None and not target.get_actor_enable_collision()
u.log('L2_SKY_READY_TO_SAVE')
assert ls.save_current_level()
assert hashlib.sha256(l1file.read_bytes()).hexdigest()==l1hash,'L1 source map changed'
report=dict(source_map='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration',target_map='/Game/WaterMirrorTown/Levels/L2/L2_Apothecary',sky=skydata,fog=fogdata,fog_color=fogcolor,protected_actor_count=len(protected),source_l1_unchanged=True,lights_and_exposure='Copied from actual L1 map',new_sky_collision=False)
(r/'Artifacts/L2-latest-L1-sky-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('L2_LATEST_L1_SKY_OK '+str(skydata['materials']))


