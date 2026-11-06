"""Blend L2 grass into the existing stone path inside each existing L3 grass strip."""
import unreal as u,json,math,ast,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/GroundTransition';BASE='/Game/Art/L3/GroundTransition'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());strips=[a for a in actors if a.get_actor_label().startswith('L3L2_Meadow_')];assert len(strips)==322
path=BASE+'/M_GrassStoneTransition';assert not ae.does_asset_exist(path),'Already created; inspect before repeating'
tree=ast.parse((R/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<scene signature>','exec'))
before={a.get_name():signature(a) for a in actors};instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
mapfile=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeGrassStoneTransition.umap';assert not backup.exists() or backup.read_bytes()==mapfile.read_bytes()
if not backup.exists():shutil.copy2(mapfile,backup)
protected_files=list((R/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap'))+[R/'Content/Art/L2/VegetationPilot/Materials/MI_PilotMeadow.uasset',R/'Content/Art/L2/VegetationPilot/Materials/MI_PilotMeadow_Parent.uasset',R/'Content/Art/L2/Detail/Materials/M_TerraceStone_World200cm.uasset']
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected_files}
grass=u.load_asset('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow');parent=u.load_asset('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow_Parent');stone=u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm')
m=tools.duplicate_asset('M_GrassStoneTransition',BASE,parent);assert m
for e in lib.get_material_expressions(m):
 if isinstance(e,u.MaterialExpressionScalarParameter):e.set_editor_property('default_value',lib.get_material_instance_scalar_parameter_value(grass,e.get_editor_property('parameter_name')))
 elif isinstance(e,u.MaterialExpressionVectorParameter):e.set_editor_property('default_value',lib.get_material_instance_vector_parameter_value(grass,e.get_editor_property('parameter_name')))
grassout=lib.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR);assert grassout
m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);m.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE)
def node(k,**props):
 e=lib.create_material_expression(m,getattr(u,'MaterialExpression'+k))
 for k,v in props.items():e.set_editor_property(k,v)
 return e
def connect(a,b,p,out=''):
 names=list(lib.get_material_expression_input_names(b))
 if p not in names and len(names)==1:p=names[0]
 assert lib.connect_material_expressions(a,out,b,p),(p,names,a.get_class().get_name(),b.get_class().get_name())
def constant(v):return node('Constant',r=v)
def multiply(a,b):
 e=node('Multiply');connect(a,e,'A');connect(b,e,'B');return e
def output(e,p):assert lib.connect_material_property(e,'',p)
def custom(code,names,kind):
 inputs=[]
 for n in names:
  item=u.CustomInput();item.set_editor_property('input_name',n);inputs.append(item)
 return node('Custom',code=code,output_type=kind,inputs=inputs)
world=node('WorldPosition');normal=node('VertexNormalWS')
sourcecustom=next(e for e in lib.get_material_expressions(stone) if isinstance(e,u.MaterialExpressionCustom));texsource=next(e for e in lib.get_material_expressions(stone) if isinstance(e,u.MaterialExpressionTextureObject))
road=custom(sourcecustom.get_editor_property('code'),['P','N','Tex'],u.CustomMaterialOutputType.CMOT_FLOAT3);connect(world,road,'P');connect(normal,road,'N');texture=node('TextureObject',texture=texsource.get_editor_property('texture'));connect(texture,road,'Tex')
code=r"""
struct FEdgeNoise {
 float Hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
 float Noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
};
FEdgeNoise paint;
float d=dot(P.xy,float2(DirX,DirY))-Edge;
float x=saturate(d/max(Width,8));
float broad=paint.Noise(P.xy/70+float2(11,37));
float fine=paint.Noise(P.xy/15+float2(3,19));
float feather=sin(x*3.14159265);
float mixed=saturate(x+(broad-.5)*.48*feather+(fine-.5)*.24*feather);
return smoothstep(.025,.975,mixed);
"""
mask=custom(code,['P','DirX','DirY','Edge','Width'],u.CustomMaterialOutputType.CMOT_FLOAT1);connect(world,mask,'P')
params=[]
for i,(name,pin,value) in enumerate([('OutwardX','DirX',0),('OutwardY','DirY',1),('InnerEdgeCoordinate','Edge',0),('BlendWidthCm','Width',75)]):
 p=node('ScalarParameter',parameter_name=name,default_value=value,use_custom_primitive_data=True,primitive_data_index=i);connect(p,mask,pin);params.append(p)
inverse=node('OneMinus');connect(mask,inverse,'Input')
output(multiply(road,inverse),u.MaterialProperty.MP_BASE_COLOR);output(multiply(grassout,mask),u.MaterialProperty.MP_EMISSIVE_COLOR);output(constant(.96),u.MaterialProperty.MP_ROUGHNESS);output(multiply(constant(.5),inverse),u.MaterialProperty.MP_SPECULAR)
lib.layout_material_expressions(m);lib.recompile_material(m);assert ae.save_loaded_asset(m)
records=[]
for a in strips:
 c=a.static_mesh_component;assert c.get_material(0)==grass,a.get_actor_label()
 side=-1 if a.get_actor_label().endswith('-1') else 1
 p=a.get_actor_location();yaw=math.radians(a.get_actor_rotation().yaw);nx=-math.sin(yaw)*side;ny=math.cos(yaw)*side;band=a.get_actor_scale3d().y*100
 edge=(p.x-nx*band/2)*nx+(p.y-ny*band/2)*ny;width=min(85,band*.72)
 values=[nx,ny,edge,width];c.set_material(0,m)
 for i,v in enumerate(values):c.set_default_custom_primitive_data_float(i,v)
 records.append(dict(object=a.get_name(),label=a.get_actor_label(),band_cm=band,blend_width_cm=width,primitive_data=values,original_material=grass.get_path_name()))
names={a.get_name() for a in strips}
for a in actors:
 now=signature(a);old=before[a.get_name()]
 if a.get_name() in names:
  for c in now['components']:c['materials']=next(x['materials'] for x in old['components'] if x['name']==c['name'])
 assert now==old,a.get_actor_label()
assert instances=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in protected.items())
assert ed.save_current_level()
(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2));(O/'instance-counts-before.json').write_text(json.dumps(instances,indent=2))
(O/'report.json').write_text(json.dumps(dict(actor_count=len(actors),grass_strips=len(records),new_actors=0,new_textures=0,shared_material=m.get_path_name(),custom_primitive_data=True,road_texture_scale_cm=200,blend_width_cm=[min(x['blend_width_cm'] for x in records),max(x['blend_width_cm'] for x in records)],original_geometry_collision_and_interactions_unchanged=True,vegetation_distribution_unchanged=True,L1_L2_and_shared_materials_unchanged=True,protected_files=protected,backup=str(backup),strips=records,map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('L3_GRASS_STONE_TRANSITION_APPLIED')
