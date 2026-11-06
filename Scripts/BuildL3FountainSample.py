"""Isolated fountain / falling-water / ripple prototype; campaign maps never saved."""
import unreal as u, math,json,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainPrototype';OUT.mkdir(parents=True,exist_ok=True)
BASE='/Game/Art/L3/FountainPrototype';MAP='/Game/WaterMirrorTown/Levels/Tests/L3_Fountain_AB'
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[123]/*.umap')}
(OUT/'campaign-hashes.json').write_text(json.dumps(protected,indent=2))
def create(name):
 p=BASE+'/Materials/'+name;m=ae.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,BASE+'/Materials',u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True);return m
def node(m,k,**p):
 e=lib.create_material_expression(m,getattr(u,'MaterialExpression'+k))
 for a,b in p.items():e.set_editor_property(a,b)
 return e
def con(a,b,p,out=''):
 names=list(lib.get_material_expression_input_names(b))
 if p not in names and len(names)==1:p=names[0]
 assert lib.connect_material_expressions(a,out,b,p),(p,names)
def val(m,v):return node(m,'Constant',r=v)
def par(m,k,v):return node(m,'ScalarParameter',parameter_name=k,default_value=v)
def op(m,k,a,b=None):
 e=node(m,k);con(a,e,'A' if b is not None else 'Input')
 if b is not None:con(b,e,'B')
 return e
def mul(m,a,b):return op(m,'Multiply',a,b)
def add(m,a,b):return op(m,'Add',a,b)
def out(e,p):assert lib.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+p))
def finish(m):
 lib.layout_material_expressions(m);lib.recompile_material(m);ae.save_loaded_asset(m);return m
def clock(m):
 e=node(m,'LinearInterpolate');con(node(m,'Time'),e,'A');con(par(m,'FixedTime',0),e,'B');con(par(m,'UseFixedTime',0),e,'Alpha');return e
flow=create('M_FountainFlow');flow.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
uv=node(flow,'TextureCoordinate');pan=node(flow,'Panner',speed_x=.09,speed_y=-.65);con(uv,pan,'Coordinate');con(clock(flow),pan,'Time')
tex=node(flow,'TextureSampleParameter2D',parameter_name='RippleNormal',texture=u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Textures/T_RippleFine'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);con(pan,tex,'UVs')
red=node(flow,'ComponentMask',r=True,g=False,b=False,a=False);con(tex,red,'Input')
tint=node(flow,'VectorParameter',parameter_name='FlowTint',default_value=u.LinearColor(.18,.65,.72,1))
out(mul(flow,mul(flow,tint,add(flow,val(flow,.65),mul(flow,red,val(flow,1.4)))),par(flow,'ExposureScale',1)),'EMISSIVE_COLOR')
out(par(flow,'FlowAmount',1),'OPACITY_MASK')
v=node(flow,'ComponentMask',r=False,g=True,b=False,a=False);con(uv,v,'Input');z=mul(flow,mul(flow,v,v),par(flow,'WaterRiseCm',0));append=node(flow,'AppendVector');con(node(flow,'Constant2Vector',r=0,g=0),append,'A');con(z,append,'B');out(append,'WORLD_POSITION_OFFSET');finish(flow)
ripple=create('M_ImpactRipple');ripple.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
uv=node(ripple,'TextureCoordinate');distance=node(ripple,'Distance');con(uv,distance,'A');con(node(ripple,'Constant2Vector',r=.5,g=.5),distance,'B')
phase=op(ripple,'Frac',add(ripple,mul(ripple,clock(ripple),par(ripple,'Speed',.7)),par(ripple,'Phase',0)))
band=op(ripple,'OneMinus',op(ripple,'Saturate',op(ripple,'Divide',op(ripple,'Abs',op(ripple,'Subtract',distance,mul(ripple,phase,val(ripple,.46)))),par(ripple,'Width',.018))))
mask=mul(ripple,mul(ripple,band,op(ripple,'OneMinus',phase)),par(ripple,'FlowAmount',1));out(mask,'OPACITY_MASK')
out(mul(ripple,node(ripple,'Constant3Vector',constant=u.LinearColor(.22,.65,.65,1)),par(ripple,'ExposureScale',1)),'EMISSIVE_COLOR');finish(ripple)
def mi(name,parent,params):
 p=BASE+'/Materials/'+name;m=ae.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(m,parent)
 for k,v in params.items():lib.set_material_instance_scalar_parameter_value(m,k,v)
 ae.save_loaded_asset(m);return m
flowbase=mi('MI_Flow',flow,{})
flowlow=mi('MI_FlowLower',flow,{'WaterRiseCm':0})
rings=[mi('MI_Ripple_'+str(i),ripple,{'Phase':i/3}) for i in range(3)]
water=mi('MI_Pool',u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/M_C_StylizedOpaque'),{'ExposureScale':1,'EdgeIntensity':.025,'RippleContrast':.16})
stone=create('M_PrototypeStone');out(node(stone,'Constant3Vector',constant=u.LinearColor(.18,.16,.12,1)),'EMISSIVE_COLOR');finish(stone)
meshes=OUT/'MeshSources';meshes.mkdir(exist_ok=True)
def norm(v):return v / math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z)
def tubes(name,paths,sides=6,steps=20):
 verts=[];uvs=[];faces=[]
 for fn,radius in paths:
  start=len(verts)
  for j in range(steps+1):
   t=j/steps;p=fn(t);a=fn(max(0,t-.001));b=fn(min(1,t+.001));tangent=norm(u.Vector(*(b[i]-a[i] for i in range(3))));ref=u.Vector(0,1,0)
   n=norm(u.MathLibrary.cross_vector_vector(tangent,ref));bn=norm(u.MathLibrary.cross_vector_vector(tangent,n))
   for k in range(sides):
    ang=2*math.pi*k/sides;off=n*(math.cos(ang)*radius)+bn*(math.sin(ang)*radius);verts.append((p[0]+off.x,p[1]+off.y,p[2]+off.z));uvs.append((k/sides,1-t))
  for j in range(steps):
   for k in range(sides):
    a=start+j*sides+k;b=start+j*sides+(k+1)%sides;c=b+sides;d=a+sides;faces.extend([(a,b,c),(a,c,d)])
 path=meshes/(name+'.obj');lines=['o '+name]+['v %.5f %.5f %.5f'%p for p in verts]+['vt %.5f %.5f'%p for p in uvs]+['f '+' '.join(str(i+1)+'/'+str(i+1) for i in f) for f in faces];path.write_text('\n'.join(lines))
 task=u.AssetImportTask();task.filename=str(path);task.destination_path=BASE+'/Meshes';task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True
 opts=u.FbxImportUI();opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False;task.options=opts;tools.import_asset_tasks([task]);m=u.load_asset(BASE+'/Meshes/'+name);assert m;return m,len(faces)
def radial(angle,r,z):return (math.cos(angle)*r,math.sin(angle)*r,z)
jets=[]
for k in range(4):
 a=k*math.pi/2;jets.append((lambda t,a=a:radial(a,65*t,350+460*t*(1-t)-19*t),2.4))
upper=[];lower=[];spray=[]
for k in range(8):
 a=k*math.pi/4
 upper.append((lambda t,a=a:radial(a,108+52*t,331-124*t*t),3.5))
 lower.append((lambda t,a=a:radial(a,197+68*t,207-186*t*t),4))
 for j in range(3):
  b=a+(j-1)*.28
  spray.append((lambda t,a=a,b=b: (math.cos(a)*265+math.cos(b)*28*t,math.sin(a)*265+math.sin(b)*28*t,22+65*t*(1-t)),.9))
jet,nj=tubes('SM_Jets',jets);up,nu=tubes('SM_UpperFall',upper);low,nl=tubes('SM_LowerFall',lower);sp,ns=tubes('SM_SplashAccent',spray,4,8)
if ae.does_asset_exist(MAP):ed.load_level(MAP)
else:assert ed.new_level(MAP)
for a in list(sc.get_all_level_actors()):sc.destroy_actor(a)
def mesh(label,m,p,s,mat,rot=None):
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p),rot or u.Rotator());a.set_actor_label(label);a.static_mesh_component.set_static_mesh(m);a.set_actor_scale3d(u.Vector(*s));a.static_mesh_component.set_material(0,mat);a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);return a
cylinder=u.load_asset('/Engine/BasicShapes/Cylinder');cube=u.load_asset('/Engine/BasicShapes/Cube');plane=u.load_asset('/Engine/BasicShapes/Plane')
for index,(ox,oy) in enumerate([(0,0),(1000,0),(0,1000),(1000,1000)]):
 prefix='F'+str(index)+'_'
 for name,z,r,depth in [('Base',0,350,25),('Mid',195,200,15),('Upper',319,112,12)]:
  mesh(prefix+name,cylinder,(ox,oy,z),(r/50,r/50,depth/100),stone)
  for k in range(24):
   a=k*math.pi/12;mesh(prefix+name+'Rim'+str(k),cube,(ox+math.cos(a)*r,oy+math.sin(a)*r,60 if name=='Base' else z+depth/2+10),(r*.27/100,.12,.9 if name=='Base' else .25),stone,u.Rotator(pitch=0,yaw=k*15+90,roll=0))
 mesh(prefix+'Pillar',cylinder,(ox,oy,165),(.45,.45,3.3),stone)
 for name,z,r in [('PoolBase',20,320),('PoolMid',207,187),('PoolUpper',331,100)]:mesh(prefix+name,cylinder,(ox,oy,z),(r/50,r/50,.012),water)
 for name,m,mat in [('Jet',jet,flowbase),('FallUpper',up,flowbase),('FallLower',low,flowlow),('Spray',sp,flowbase)]:mesh(prefix+name,m,(ox,oy,0),(1,1,1),mat)
 for tier,r,z,size in [('Base',265,21.5,65),('Mid',160,208.5,43)]:
  for k in range(8):
   a=k*math.pi/4
   for j in range(3):mesh(prefix+'Ripple'+tier+str(k)+'_'+str(j),plane,(ox+math.cos(a)*r,oy+math.sin(a)*r,z+j*.12),(size/100,size/100,1),rings[j])
mesh('Ground',cube,(500,500,-35),(35,35,.2),u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/M_TestGround'))
sun=sc.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,800),u.Rotator(-55,-25,0));sun.get_component_by_class(u.DirectionalLightComponent).set_editor_property('intensity',5)
sky=sc.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,800));sky.get_component_by_class(u.SkyLightComponent).set_editor_property('intensity',1)
pp=sc.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_editor_property('unbound',True)
settings=pp.get_editor_property('settings')
for k,v in [('override_auto_exposure_min_brightness',True),('override_auto_exposure_max_brightness',True),('auto_exposure_min_brightness',1),('auto_exposure_max_brightness',1),('override_auto_exposure_bias',True),('auto_exposure_bias',0)]:settings.set_editor_property(k,v)
pp.set_editor_property('settings',settings)
assert ed.save_current_level()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
(OUT/'build-report.json').write_text(json.dumps(dict(map=MAP,campaign_maps_unchanged=True,triangles=dict(jets=nj,upper=nu,lower=nl,splash=ns),actors=len(sc.get_all_level_actors()),notes=['Proxy fountain architecture only, not final G01 model','Mesh splash accent avoids unbounded particle simulation','No collision, evidence or interaction components changed','Test-only water rise envelope 70cm / 3sec; production binding pending']),indent=2))
u.log('FOUNTAIN_BUILD_OK')
