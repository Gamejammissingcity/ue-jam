import unreal,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();src=r/'SourceArt/PolyHaven/Ground';ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);at=unreal.AssetToolsHelpers.get_asset_tools();folder='/Game/Art/L1/Textures/Ground';textures={}
for p in list(src.glob('*.jpg'))+list(src.glob('*.png')):
 path=folder+'/T_PH_'+p.stem
 if not ae.does_asset_exist(path):
  task=unreal.AssetImportTask();task.filename=str(p);task.destination_path=folder;task.destination_name='T_PH_'+p.stem;task.automated=True;task.save=True;at.import_asset_tasks([task])
 tex=ae.load_asset(path);normal='nor_dx' in p.stem;rough='rough' in p.stem;tex.set_editor_property('srgb',not(normal or rough))
 if normal:tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
 ae.save_loaded_asset(tex);textures[p.stem]=tex
m=ae.load_asset('/Game/Art/L1/Materials/Ground/M_L1_GrassSoilWet');assert m;expressions=unreal.MaterialEditingLibrary.get_material_expressions(m);customs=[n for n in expressions if isinstance(n,unreal.MaterialExpressionCustom)];assert len(customs)==2,'Expected original sample graph'
params={str(n.get_editor_property('parameter_name')):n for n in expressions if isinstance(n,unreal.MaterialExpressionScalarParameter)}
def scalar(name,val):
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',val);return n
pos=next(n for n in expressions if isinstance(n,unreal.MaterialExpressionWorldPosition));uv=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionCustom);uv.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT2);i=unreal.CustomInput();i.set_editor_property('input_name','Pos');j=unreal.CustomInput();j.set_editor_property('input_name','Size');uv.set_editor_property('inputs',[i,j]);uv.set_editor_property('code','return Pos.xy/max(Size,10);');unreal.MaterialEditingLibrary.connect_material_expressions(pos,'',uv,'Pos');tile=scalar('TextureTileSizeCm',150);unreal.MaterialEditingLibrary.connect_material_expressions(tile,'',uv,'Size')
inputs={}
for key,texkey in [('GrassTex','leafy_grass_diff_1k'),('SoilTex','brown_mud_02_diff_1k'),('GrassRoughTex','leafy_grass_rough_1k'),('SoilRoughTex','brown_mud_02_rough_1k'),('GrassNormal','leafy_grass_nor_dx_1k'),('SoilNormal','brown_mud_02_nor_dx_1k')]:
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionTextureSampleParameter2D);n.set_editor_property('parameter_name',key);n.set_editor_property('texture',textures[texkey])
 n.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if 'Normal' in key else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if 'Rough' in key else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
 unreal.MaterialEditingLibrary.connect_material_expressions(uv,'',n,'UVs');inputs[key]=n
strength=scalar('TextureStrength',.55);normalstrength=scalar('NormalStrength',.22);roughstrength=scalar('RoughnessDetailStrength',.35)
basecode=customs[0].get_editor_property('code');prefix=basecode[:basecode.index('float3 c=')]
def wire(n):
 arr=list(n.get_editor_property('inputs'))
 for key in list(inputs)+['TextureStrength','NormalStrength','RoughnessDetailStrength']:
  q=unreal.CustomInput();q.set_editor_property('input_name',key);arr.append(q)
 n.set_editor_property('inputs',arr)
 for key,t in inputs.items():unreal.MaterialEditingLibrary.connect_material_expressions(t,'RGB',n,key)
 for key,t in [('TextureStrength',strength),('NormalStrength',normalstrength),('RoughnessDetailStrength',roughstrength)]:unreal.MaterialEditingLibrary.connect_material_expressions(t,'',n,key)
for n in customs:
 wire(n)
 if n.get_editor_property('output_type')==unreal.CustomMaterialOutputType.CMOT_FLOAT3:
  n.set_editor_property('code',prefix+'''float gl=dot(GrassTex,float3(.2126,.7152,.0722));float sl=dot(SoilTex,float3(.2126,.7152,.0722));
float gd=lerp(1,clamp(gl*4,.5,1.5),TextureStrength);float sd=lerp(1,clamp(sl*6,.5,1.5),TextureStrength);
float3 c=lerp(Grass*gd,Soil*sd,dirt);c=lerp(c,Wet*sd,wet);c*=1+macro*.04;return lerp(Outside,c,patch);''')
 else:n.set_editor_property('code',prefix+'''float gr=lerp(GrassR,clamp(GrassRoughTex.r,.65,1),RoughnessDetailStrength);float sr=lerp(SoilR,clamp(SoilRoughTex.r,.65,1),RoughnessDetailStrength);return lerp(.88,lerp(lerp(gr,sr,dirt),WetR+(.08*(SoilRoughTex.r-.5)),wet),patch);''')
normal=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionCustom);normal.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3);normal.set_editor_property('inputs',list(customs[0].get_editor_property('inputs')));normal.set_editor_property('code',prefix+'''float3 n=normalize(lerp(GrassNormal,SoilNormal,max(dirt,wet)));return normalize(lerp(float3(0,0,1),n,NormalStrength*patch));''')
# Connect original parameter/world inputs by their original custom names.
all_expr=unreal.MaterialEditingLibrary.get_material_expressions(m)
name_map={'Grass':'GrassColor','Soil':'SoilColor','Wet':'WetSoilColor','Outside':'ExistingGroundColor','Min':'SampleMin','Max':'SampleMax','WetWidth':'WetBandWidth','PathWidth':'PathHalfWidth','GrassR':'GrassRoughness','SoilR':'SoilRoughness','WetR':'WetRoughness'}
for key,param in name_map.items():
 node=next(n for n in all_expr if isinstance(n,(unreal.MaterialExpressionVectorParameter,unreal.MaterialExpressionScalarParameter)) and str(n.get_editor_property('parameter_name'))==param);unreal.MaterialEditingLibrary.connect_material_expressions(node,'',normal,key)
unreal.MaterialEditingLibrary.connect_material_expressions(pos,'',normal,'Pos')
for key,n in inputs.items():unreal.MaterialEditingLibrary.connect_material_expressions(n,'RGB',normal,key)
for key,n in [('TextureStrength',strength),('NormalStrength',normalstrength),('RoughnessDetailStrength',roughstrength)]:unreal.MaterialEditingLibrary.connect_material_expressions(n,'',normal,key)
unreal.MaterialEditingLibrary.connect_material_property(normal,'',unreal.MaterialProperty.MP_NORMAL);unreal.MaterialEditingLibrary.recompile_material(m);ae.save_loaded_asset(m)
(src/'ue-import-report.json').write_text(json.dumps(dict(textures=[t.get_path_name() for t in textures.values()],material=m.get_path_name(),tile_size_cm=150,color_detail_strength=.55,normal_strength=.22,roughness_detail=.35),indent=2),encoding='utf-8')
