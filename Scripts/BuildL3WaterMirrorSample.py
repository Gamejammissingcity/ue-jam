"""Isolated water surface A/B sample. Never edits campaign maps."""
import unreal as u,math,json,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype'
BASE='/Game/Art/L3/WaterMirrorPrototype';MAP='/Game/WaterMirrorTown/Levels/Tests/L3_WaterMirror_AB'
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[123]/*.umap')}
def load(p):
 a=u.load_asset(p);assert a,p
 return a
textures=[]
for name,rel in [('T_RippleBroad','GodotLearning/water_normal_a.png'),('T_RippleFine','GodotLearning/water_normal_b.png'),('T_WaterReference1K','ProcTexture/water-water-surface-1k/normal.png')]:
 p=BASE+'/Textures/'+name
 if not ae.does_asset_exist(p):
  task=u.AssetImportTask();task.filename=str(OUT/rel);task.destination_path=BASE+'/Textures';task.destination_name=name;task.automated=True;task.save=True;tools.import_asset_tasks([task])
 t=load(p);t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);t.set_editor_property('srgb',False);t.set_editor_property('flip_green_channel',True);ae.save_loaded_asset(t);textures.append(t)
def create(name):
 p=BASE+'/Materials/'+name
 m=ae.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,BASE+'/Materials',u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(m)
 return m
def expression(m,cls,**props):
 e=lib.create_material_expression(m,getattr(u,'MaterialExpression'+cls))
 for k,v in props.items():e.set_editor_property(k,v)
 return e
def scalar(m,v):return expression(m,'Constant',r=v)
def vec(m,v):return expression(m,'Constant3Vector',constant=u.LinearColor(*v,1))
def param(m,name,v):return expression(m,'ScalarParameter',parameter_name=name,default_value=v)
def connect(a,b,pin,out=''):
 names=list(lib.get_material_expression_input_names(b))
 if pin not in names:
  alias={'Coordinates':'UVs','VectorInput':'Input'}
  wanted=alias.get(pin,pin)
  if wanted in names:pin=wanted
  elif len(names)==1:pin=names[0]
 assert lib.connect_material_expressions(a,out,b,pin),(a.get_class().get_name(),b.get_class().get_name(),pin,names)

def output(a,m,p):assert lib.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+p))
def mul(m,a,b):
 e=expression(m,'Multiply');connect(a,e,'A');connect(b,e,'B');return e
def add(m,a,b):
 e=expression(m,'Add');connect(a,e,'A');connect(b,e,'B');return e
def finish(m):
 lib.layout_material_expressions(m);lib.recompile_material(m);assert ae.save_loaded_asset(m);return m
def plain(name,color,unlit=False,roughness=.7):
 m=create(name);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
 output(vec(m,color),m,'EMISSIVE_COLOR' if unlit else 'BASE_COLOR');output(scalar(m,roughness),m,'ROUGHNESS');return finish(m)
baseline=plain('M_Baseline_Flat',(.025,.20,.23),True)
stone=plain('M_TestStone',(.25,.27,.25));wood=plain('M_TestWood',(.16,.09,.035));bottom=plain('M_TestBottom',(.28,.25,.16));ground=plain('M_TestGround',(.08,.10,.12))
marker=plain('M_TestDepthMarker',(.9,.62,.16),True)
materials={}
for mode in ['A_Surface','B_SingleLayerWater']:
 m=create('M_'+mode);m.set_editor_property('two_sided',True)
 if mode.startswith('A'):
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
 else:
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE)
  enum=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel) if 'SINGLELAYERWATER' in k.replace('_','').upper())
  m.set_editor_property('shading_model',enum)
 tint=expression(m,'VectorParameter',parameter_name='SurfaceTint',default_value=u.LinearColor(.018,.16,.20,1))
 output(tint,m,'BASE_COLOR');output(param(m,'Roughness',.20),m,'ROUGHNESS');output(scalar(m,.5),m,'SPECULAR')
 output(param(m,'Opacity',.68 if mode.startswith('A') else .12),m,'OPACITY')
 clock=expression(m,'Time');fixed=param(m,'FixedTime',0);use=param(m,'UseFixedTime',0)
 tm=expression(m,'LinearInterpolate');connect(clock,tm,'A');connect(fixed,tm,'B');connect(use,tm,'Alpha')
 samples=[]
 for i,t in enumerate(textures[:2]):
  uv=expression(m,'TextureCoordinate',u_tiling=1.5 if i==0 else 3.0,v_tiling=1.5 if i==0 else 3.0)
  pan=expression(m,'Panner',speed_x=.018 if i==0 else -.011,speed_y=.009 if i==0 else .016)
  connect(uv,pan,'Coordinate');connect(tm,pan,'Time')
  tex=expression(m,'TextureSampleParameter2D',parameter_name='NormalBroad' if i==0 else 'NormalFine',texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  connect(pan,tex,'Coordinates')
  samples.append(tex)
 mix=expression(m,'LinearInterpolate');connect(samples[0],mix,'A',out='RGB');connect(samples[1],mix,'B',out='RGB');connect(scalar(m,.35),mix,'Alpha')
 normal=expression(m,'LinearInterpolate');connect(vec(m,(0,0,1)),normal,'A');connect(mix,normal,'B');connect(param(m,'NormalStrength',.22),normal,'Alpha')
 normalize=expression(m,'Normalize');connect(normal,normalize,'VectorInput');output(normalize,m,'NORMAL')
 uv=expression(m,'TextureCoordinate');center=expression(m,'Constant2Vector',r=.5,g=.5)
 dist=expression(m,'Distance');connect(uv,dist,'A');connect(center,dist,'B')
 sub=expression(m,'Subtract');connect(dist,sub,'A');connect(scalar(m,.45),sub,'B')
 ab=expression(m,'Abs');connect(sub,ab,'Input')
 dv=expression(m,'Divide');connect(ab,dv,'A');connect(scalar(m,.025),dv,'B')
 inv=expression(m,'OneMinus');connect(dv,inv,'Input');rim=expression(m,'Saturate');connect(inv,rim,'Input')
 edge=mul(m,mul(m,rim,param(m,'EdgeIntensity',.45)),vec(m,(.10,.70,.52)))
 output(add(m,edge,mul(m,tint,scalar(m,.025))),m,'EMISSIVE_COLOR')
 if mode.startswith('B'):
  existing=[e for e in lib.get_material_expressions(m) if isinstance(e,u.MaterialExpressionSingleLayerWaterMaterialOutput)]
  water=existing[0] if existing else expression(m,'SingleLayerWaterMaterialOutput')
  for extra in existing[1:]:lib.delete_material_expression(m,extra)
  pins=lib.get_material_expression_input_names(water)
  for needle,value in [('Scattering',(.002,.006,.008)),('Absorption',(.012,.004,.002)),('Phase',.15),('ColorScale',(1,1,1))]:
   pin=next(p for p in pins if needle.lower() in p.replace(' ','').lower())
   connect(vec(m,value) if isinstance(value,tuple) else scalar(m,value),water,pin)
 materials[mode]=finish(m)
# Deliberately create a separate small test map; all campaign map hashes are guarded.
if ae.does_asset_exist(MAP):
 assert ed.load_level(MAP)
 for old in list(scene.get_all_level_actors()):
  if old.actor_has_tag('WaterSample') or old.get_actor_label().startswith('Hero_') or isinstance(old,(u.DirectionalLight,u.SkyLight,u.SkyAtmosphere,u.PostProcessVolume)):scene.destroy_actor(old)
else:assert ed.new_level(MAP)
def actor(name,mesh,p,scale=(1,1,1),mat=None,yaw=0):
 a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p),u.Rotator(yaw=yaw));a.set_actor_label(name);a.tags=[u.Name('WaterSample')];a.set_actor_scale3d(u.Vector(*scale));a.set_actor_enable_collision(False)
 c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 if mat:
  for i in range(len(mesh.static_materials)):c.set_material(i,mat)
 return a
cube=load('/Engine/BasicShapes/Cube');cylinder=load('/Engine/BasicShapes/Cylinder')
actor('SampleGround',cube,(0,0,-60),(22,26,.5),ground)
def pool(prefix,x,y,mat):
 actor(prefix+'_Bottom',cylinder,(x,y,-25),(2,2,.08),bottom)
 actor(prefix+'_DepthMarkerX',cube,(x,y,-15),(1.2,.08,.02),marker)
 actor(prefix+'_DepthMarkerY',cube,(x,y,-15),(.08,1.2,.02),marker)
 for j in range(12):
  t=j*math.pi/6;actor(prefix+'_Rim_'+str(j),cube,(x+112*math.cos(t),y+112*math.sin(t),-5),(.27,.64,.34),stone,t*180/math.pi)
 return actor(prefix+'_Water',cylinder,(x,y,0),(2,2,.02),mat)
for i,mat in enumerate([baseline,materials['A_Surface'],materials['B_SingleLayerWater']]):
 pool('Hero_'+str(i),-330+i*330,-650,mat)
 a=scene.spawn_actor_from_class(u.TextRenderActor,u.Vector(-330+i*330+120,-785,20),u.Rotator(yaw=-90));a.set_actor_label('Hero_Label_'+str(i));a.text_render.set_text(['CURRENT FLAT','A: SURFACE','B: SINGLE LAYER'][i]);a.text_render.set_world_size(26)
for i in range(16):
 x=-450+(i%4)*300;y=-100+(i//4)*300;pool('Bench_%02d'%i,x,y,materials['A_Surface'])
light=scene.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1200),u.Rotator(pitch=-45,yaw=-35))
light.get_component_by_class(u.DirectionalLightComponent).set_editor_property('intensity',3.0)
light.get_component_by_class(u.DirectionalLightComponent).set_editor_property('atmosphere_sun_light',True)
scene.spawn_actor_from_class(u.SkyAtmosphere,u.Vector())
sky=scene.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,800))
sky.get_component_by_class(u.SkyLightComponent).set_editor_property('intensity',1.0);sky.get_component_by_class(u.SkyLightComponent).set_editor_property('real_time_capture',True)
pp=scene.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_editor_property('unbound',True)
settings=pp.get_editor_property('settings')
for k,v in dict(override_auto_exposure_min_brightness=True,auto_exposure_min_brightness=1.0,override_auto_exposure_max_brightness=True,auto_exposure_max_brightness=1.0,override_auto_exposure_bias=True,auto_exposure_bias=0.0,override_motion_blur_amount=True,motion_blur_amount=0.0).items():settings.set_editor_property(k,v)
pp.set_editor_property('settings',settings)
assert ed.save_current_level()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items()),'Campaign map changed'
(OUT/'campaign-hashes.json').write_text(json.dumps(protected,indent=2))
(OUT/'build-report.json').write_text(json.dumps(dict(map=MAP,materials={k:v.get_path_name() for k,v in materials.items()},textures=[t.get_path_name() for t in textures],surface_cm=200,bench_count=16,no_campaign_changes=True),indent=2))
u.log('WATER_MIRROR_SAMPLE_BUILD_OK')
