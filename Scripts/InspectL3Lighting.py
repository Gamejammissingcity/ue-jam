import unreal as u,json,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/LightingAudit';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors())
def read(obj,keys):
 d={}
 for key in keys:
  try:
   v=obj.get_editor_property(key)
   if isinstance(v,(bool,int,float,str)):d[key]=v
   elif isinstance(v,u.Object):d[key]=v.get_path_name()
   else:d[key]=str(v)
  except Exception:pass
 return d
lights=[];environment=[];pp=[];materials={};counts=collections.Counter()
for a in actors:
 for c in a.get_components_by_class(u.LightComponentBase):
  p=a.get_actor_location();r=a.get_actor_rotation();lights.append(dict(label=a.get_actor_label(),type=a.get_class().get_name(),component=c.get_class().get_name(),position=[p.x,p.y,p.z],rotation=[r.pitch,r.yaw,r.roll],settings=read(c,['intensity','light_color','cast_shadows','cast_dynamic_shadows','indirect_lighting_intensity','volumetric_scattering_intensity','affect_dynamic_indirect_lighting','atmosphere_sun_light','source_angle','dynamic_shadow_distance_movable_light','mobility','visible','hidden_in_game','real_time_capture','lower_hemisphere_is_black','lower_hemisphere_color','source_type','cubemap','sky_distance_threshold'])))
 if any(n in a.get_class().get_name() for n in ['Sky','Atmosphere','HeightFog','VolumetricCloud']):environment.append(dict(label=a.get_actor_label(),type=a.get_class().get_name()))
 if isinstance(a,u.PostProcessVolume):
  s=a.get_editor_property('settings');pp.append(dict(label=a.get_actor_label(),volume=read(a,['unbound','enabled','priority','blend_weight','blend_radius']),settings=read(s,['override_auto_exposure_method','auto_exposure_method','override_auto_exposure_bias','auto_exposure_bias','override_auto_exposure_min_brightness','auto_exposure_min_brightness','override_auto_exposure_max_brightness','auto_exposure_max_brightness','override_auto_exposure_apply_physical_camera_exposure','auto_exposure_apply_physical_camera_exposure','override_dynamic_global_illumination_method','dynamic_global_illumination_method','override_reflection_method','reflection_method','override_color_saturation','color_saturation','override_motion_blur_amount','motion_blur_amount','bloom_intensity','ambient_occlusion_intensity','lumen_scene_lighting_quality','lumen_final_gather_quality','lumen_reflection_quality'])))
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or not c.is_visible():continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m:continue
   path=m.get_path_name();counts[path]+=1
   if path in materials:continue
   base=m;seen=set()
   while isinstance(base,u.MaterialInstance) and base.get_path_name() not in seen:
    seen.add(base.get_path_name());base=base.get_editor_property('parent')
   materials[path]=dict(base=base.get_path_name() if base else None,settings=read(base,['shading_model','blend_mode','two_sided']) if base else {})
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();cvars={}
for key in ['r.DynamicGlobalIlluminationMethod','r.ReflectionMethod','r.GenerateMeshDistanceFields','r.Shadow.Virtual.Enable','r.Lumen.DiffuseIndirect.Allow','r.Lumen.Reflections.Allow','r.DefaultFeature.AutoExposure','r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange','r.SkyAtmosphere','r.VolumetricFog','sg.GlobalIlluminationQuality','sg.ShadowQuality','sg.ReflectionQuality']:
 try:cvars[key]=u.SystemLibrary.get_console_variable_int_value(key)
 except Exception:pass
for p,m in materials.items():m['visible_component_slots']=counts[p]
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';(O/'report.json').write_text(json.dumps(dict(map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),read_only=True,actor_count=len(actors),lights=lights,environment=environment,postprocess=pp,cvars=cvars,materials=materials),ensure_ascii=False,indent=2));u.log('L3_LIGHTING_AUDIT_OK lights='+str(len(lights)))
