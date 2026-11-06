import unreal as u,json,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SoftLightingPilot';BASE='/Game/Art/L3/SoftLightingPilot';MAP='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
protected=json.loads((O/'campaign-hashes.json').read_text());snap=json.loads((O/'street-snapshot.json').read_text());assert ed.load_level(MAP) if ae.does_asset_exist(MAP) else ed.new_level(MAP)
def unpack(t):return u.Transform(location=u.Vector(*t[0]),rotation=u.Quat(*t[1]).rotator(),scale=u.Vector(*t[2]))
records=[dict(r,mesh=u.load_asset(r['mesh']),mats=[u.load_asset(m) if m else None for m in r['mats']],transform=unpack(r['transform'])) for r in snap['records']]
buckets={i:dict(mesh=u.load_asset(b['mesh']),mats=[u.load_asset(m) if m else None for m in b['mats']],transforms=[unpack(t) for t in b['transforms']]) for i,b in enumerate(snap['buckets'])}
for a in list(sc.get_all_level_actors()):sc.destroy_actor(a)
for rec in records:
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label(rec['label']);a.set_actor_transform(rec['transform'],False,False);c=a.static_mesh_component;c.set_static_mesh(rec['mesh']);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);c.set_cast_shadow(rec['shadow'])
 for i,m in enumerate(rec['mats']):
  if m:c.set_material(i,m)
 if rec['custom']:
  try:
   for j,v in enumerate(rec['custom']):c.set_custom_primitive_data_float(j,v)
  except Exception:pass
for r in snap.get('texts',[]):
 a=sc.spawn_actor_from_class(u.TextRenderActor,u.Vector());a.set_actor_label(r['label']);a.set_actor_transform(unpack(r['transform']),False,False);a.text_render.set_text(r['text']);a.text_render.set_world_size(r['size']);a.text_render.set_text_render_color(u.Color(*r['color']));a.set_actor_enable_collision(False)
 if r['material']:a.text_render.set_material(0,u.load_asset(r['material']))
# Fill the cropped city base with an existing meadow material in both A and B.
a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(19500,8350,-110));a.set_actor_label('Pilot_OuterGround');a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'));a.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow'));a.set_actor_scale3d(u.Vector(65,65,.25));a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
graph=ae.load_asset(BASE+'/PCG_PilotStreet') or ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',BASE+'/PCG_PilotStreet');assert graph
for n in list(graph.nodes):graph.remove_node(n)
graph.set_editor_property('is_template',False);graph.set_editor_property('use_hierarchical_generation',False)
for bucket in buckets.values():
 points=[]
 for i,t in enumerate(bucket['transforms']):point=u.PCGPoint();point.transform=t;point.density=1;point.seed=i+20261105;points.append(point)
 node,settings=graph.add_node_of_type(u.PCGCreatePointsSettings);settings.points_to_create=points;settings.cull_points_outside_volume=False
 spawn,settings=graph.add_node_of_type(u.PCGStaticMeshSpawnerSettings);settings.set_editor_property('execute_on_gpu',False);settings.set_mesh_selector_type(u.PCGMeshSelectorWeighted);selector=settings.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False);entry=u.PCGMeshSelectorWeightedEntry();d=entry.get_editor_property('descriptor');d.set_editor_property('static_mesh',bucket['mesh']);d.set_editor_property('override_materials',bucket['mats']);body=d.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);d.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',d);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);graph.add_edge(node,'Out',spawn,'In')
ae.save_loaded_asset(graph);volume=sc.spawn_actor_from_class(u.PCGVolume,u.Vector());volume.set_actor_label('Pilot_StreetInstances');volume.set_actor_enable_collision(False);pcg=volume.get_component_by_class(u.PCGComponent);pcg.set_graph(graph);pcg.generate_local(True)
sun=sc.spawn_actor_from_class(u.DirectionalLight,u.Vector(19500,8000,2500),u.Rotator(pitch=-45,yaw=-30));sun.set_actor_label('Pilot_Sun');sun.get_component_by_class(u.DirectionalLightComponent).set_intensity(100000);sun.get_component_by_class(u.DirectionalLightComponent).set_mobility(u.ComponentMobility.MOVABLE);sun.get_component_by_class(u.DirectionalLightComponent).set_editor_property('atmosphere_sun_light',True)
sky=sc.spawn_actor_from_class(u.SkyLight,u.Vector(19500,8000,1800));sky.set_actor_label('Pilot_SkyLight');sky.get_component_by_class(u.SkyLightComponent).set_mobility(u.ComponentMobility.MOVABLE);sky.get_component_by_class(u.SkyLightComponent).set_editor_property('real_time_capture',True)
sc.spawn_actor_from_class(u.SkyAtmosphere,u.Vector());pp=sc.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_actor_label('Pilot_PostProcess');pp.set_editor_property('unbound',True);s=pp.get_editor_property('settings')
for k,v in dict(override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_bias=True,auto_exposure_bias=-14,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_motion_blur_amount=True,motion_blur_amount=0,override_color_saturation=True,color_saturation=u.Vector4(1,1,1,1.1)).items():s.set_editor_property(k,v)
pp.set_editor_property('settings',s);expected=sum(len(b['transforms']) for b in buckets.values());state=dict(at=time.monotonic())
def tick(dt):
 if state.get('busy'):return
 try:
  count=sum(c.get_instance_count() for c in volume.get_components_by_class(u.InstancedStaticMeshComponent))
  if count!=expected:
   if time.monotonic()-state['at']>120:raise RuntimeError((count,expected))
   return
  state['busy']=True
  assert ed.save_current_level();assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());(O/'baseline.json').write_text(json.dumps(dict(map=MAP,static_mesh_actors=len(records)+1,instances=expected,instance_mesh_groups=len(buckets),source_roi=[16500,22000,6200,11200],campaign_maps_unchanged=True),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('SOFT_LIGHT_BASELINE_OK');u.SystemLibrary.quit_editor()
 except Exception:(O/'baseline-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
