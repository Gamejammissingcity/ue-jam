"""Soft animation-style candidate; all material edits are pilot-only copies."""
import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SoftLightingPilot';BASE='/Game/Art/L3/SoftLightingPilot';A='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline';B='/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert (O/'baseline.json').exists();assert ed.load_level(A);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();assert u.EditorLoadingAndSavingUtils.save_map(world,B);world=None;assert ed.load_level(B);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();assert B in world.get_path_name()
def node(m,k,**props):
 e=lib.create_material_expression(m,getattr(u,'MaterialExpression'+k))
 for k,v in props.items():e.set_editor_property(k,v)
 return e
def out(m,e,p):assert lib.connect_material_property(e,'',p)
def mul(m,a,b):
 e=node(m,'Multiply');assert lib.connect_material_expressions(a,'',e,'A');assert lib.connect_material_expressions(b,'',e,'B');return e
def value(m,v):return node(m,'Constant',r=v)
master=u.load_asset(BASE+'/Materials/M_PilotSoftPaint') or tools.create_asset('M_PilotSoftPaint',BASE+'/Materials',u.Material,u.MaterialFactoryNew());assert master;lib.delete_all_material_expressions(master);master.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
source=next(u.load_asset(r['path']) for r in json.loads((O/'source-materials.json').read_text()) if r['base'] and 'PaintedStructure' in r['base']);texture=lib.get_material_instance_texture_parameter_value(source,'BaseTexture');assert texture
tex=node(master,'TextureSampleParameter2D',parameter_name='BaseTexture',texture=texture);tint=node(master,'VectorParameter',parameter_name='Tint',default_value=u.LinearColor(1,1,1,1));albedo=mul(master,tex,tint);out(master,albedo,u.MaterialProperty.MP_BASE_COLOR);out(master,mul(master,albedo,value(master,1536)),u.MaterialProperty.MP_EMISSIVE_COLOR);out(master,value(master,.95),u.MaterialProperty.MP_ROUGHNESS);out(master,value(master,.08),u.MaterialProperty.MP_SPECULAR);lib.recompile_material(master);ae.save_loaded_asset(master)
replacements={};changed=0
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m:continue
   path=m.get_path_name();root=m;seen=set()
   while isinstance(root,u.MaterialInstance) and root.get_path_name() not in seen:seen.add(root.get_path_name());root=root.get_editor_property('parent')
   if not root or 'PaintedStructure' not in root.get_name():continue
   if path not in replacements:
    assert isinstance(m,u.MaterialInstanceConstant);name=m.get_name()+'_Soft_'+hashlib.sha1(path.encode()).hexdigest()[:6];mi=u.load_asset(BASE+'/Materials/'+name) or tools.duplicate_asset(name,BASE+'/Materials',m);assert mi;lib.set_material_instance_parent(mi,master);lib.set_material_instance_vector_parameter_value(mi,'Tint',lib.get_material_instance_vector_parameter_value(m,'Tint'));lib.set_material_instance_texture_parameter_value(mi,'BaseTexture',lib.get_material_instance_texture_parameter_value(m,'BaseTexture'));ae.save_loaded_asset(mi);replacements[path]=mi
   c.set_material(i,replacements[path]);changed+=1
actors=list(sc.get_all_level_actors());sun=next(a for a in actors if isinstance(a,u.DirectionalLight));sun.set_actor_rotation(u.Rotator(pitch=-38,yaw=135),False);light=sun.get_component_by_class(u.DirectionalLightComponent);light.set_intensity(55000);light.set_editor_property('use_temperature',True);light.set_editor_property('temperature',5600);light.set_editor_property('shadow_amount',.5)
for key,value_ in [('light_source_angle',4.0),('shadow_sharpen',0.0)]:
 try:light.set_editor_property(key,value_)
 except Exception:pass
sky=next(a for a in actors if isinstance(a,u.SkyLight));c=sky.get_component_by_class(u.SkyLightComponent);c.set_intensity(1.8);c.set_editor_property('lower_hemisphere_is_black',False)
pp=next(a for a in actors if isinstance(a,u.PostProcessVolume));s=pp.get_editor_property('settings')
for k,v in dict(auto_exposure_bias=-13.5,color_saturation=u.Vector4(1,1,1,.94),override_color_contrast=True,color_contrast=u.Vector4(1,1,1,.94),override_bloom_intensity=True,bloom_intensity=.2,override_ambient_occlusion_intensity=True,ambient_occlusion_intensity=.3).items():s.set_editor_property(k,v)
pp.set_editor_property('settings',s)
# A low-cost opaque sky gradient fills the black horizon without new texture downloads.
skymat=u.load_asset(BASE+'/Materials/M_PilotPastelSky') or tools.create_asset('M_PilotPastelSky',BASE+'/Materials',u.Material,u.MaterialFactoryNew());assert skymat;lib.delete_all_material_expressions(skymat);skymat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);skymat.set_editor_property('two_sided',True);skymat.set_editor_property('is_sky',False)
pos=node(skymat,'WorldPosition');custom=node(skymat,'Custom',code='float h=saturate(normalize(P-float3(19500,8350,0)).z*1.5+0.15);return lerp(float3(.48,.68,.82),float3(.20,.45,.76),h)*6000;',output_type=u.CustomMaterialOutputType.CMOT_FLOAT3);inp=u.CustomInput();inp.set_editor_property('input_name','P');custom.set_editor_property('inputs',[inp]);assert lib.connect_material_expressions(pos,'',custom,'P');out(skymat,custom,u.MaterialProperty.MP_EMISSIVE_COLOR);lib.recompile_material(skymat);ae.save_loaded_asset(skymat)
a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(19500,8350,0));a.set_actor_label('Pilot_PastelSky');a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Sphere'));a.static_mesh_component.set_material(0,skymat);a.set_actor_scale3d(u.Vector(250,250,250));a.static_mesh_component.set_cast_shadow(False);a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
assert B in u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name();assert ed.save_current_level()
for filename in ['campaign-hashes.json','source-asset-hashes.json']:
 assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in json.loads((O/filename).read_text()).items()),filename
(O/'candidate.json').write_text(json.dumps(dict(map=B,baseline=A,material_copies={p:m.get_path_name() for p,m in replacements.items()},replaced_material_slots=changed,sun_intensity=55000,sun_temperature=5600,sky_intensity=1.8,exposure_bias=-13.5,ambient_floor_emission=1536,new_textures=0,new_local_lights=0,volumetric_fog=False,preview_shadow_filter='Stable PCF; r.Shadow.FilterMethod=0 in both A and B; directional shadow amount 0.5',campaign_maps_and_source_materials_unchanged=True),ensure_ascii=False,indent=2));u.log('SOFT_LIGHT_CANDIDATE_OK')
