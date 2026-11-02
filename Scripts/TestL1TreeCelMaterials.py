"""Local cel-material experiment; preserves gameplay and shared source materials."""
import hashlib
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/TreeCelTest';OUT.mkdir(parents=True,exist_ok=True)
DEST='/Game/Art/L1/Materials/TreeCelTest'
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
lib=unreal.MaterialEditingLibrary
assert editor.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(scene.get_all_level_actors())
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()

def signature(a):
    p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();c=a.get_component_by_class(unreal.StaticMeshComponent)
    return [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z,str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]

protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,(unreal.WMNode,unreal.PlayerStart))}
sun=max((a for a in actors if isinstance(a,unreal.DirectionalLight)),key=lambda a:a.get_component_by_class(unreal.DirectionalLightComponent).get_editor_property('intensity'))
f=sun.get_actor_forward_vector();light=(-f.x,-f.y,-f.z)
path=DEST+'/M_L1_CelPainted'
m=assets.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_L1_CelPainted',DEST,unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(m)
m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True);m.set_editor_property('opacity_mask_clip_value',.2)

def scalar(name,value):
    n=lib.create_material_expression(m,unreal.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);return n

def vector(name,value):
    n=lib.create_material_expression(m,unreal.MaterialExpressionVectorParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',unreal.LinearColor(*value,1));return n

nodes={'N':lib.create_material_expression(m,unreal.MaterialExpressionVertexNormalWS),'P':lib.create_material_expression(m,unreal.MaterialExpressionWorldPosition),'Center':lib.create_material_expression(m,unreal.MaterialExpressionObjectPositionWS),'L':vector('LightDirection',light),'Bright':vector('BrightColor',(.52,.35,.14)),'Middle':vector('MiddleColor',(.31,.20,.09)),'Dark':vector('DarkColor',(.16,.115,.06))}
for name,value in [('ToneCount',3),('DarkThreshold',.38),('LightThreshold',.68),('EdgeSoftness',.012),('CanopyNormalBlend',0),('PaintScaleCm',65),('PaintBreakup',.07),('PaintPatchStrength',.08),('TextureDetailStrength',.15),('TextureColorStrength',0)]:nodes[name]=scalar(name,value)
tex=lib.create_material_expression(m,unreal.MaterialExpressionTextureSampleParameter2D);tex.set_editor_property('parameter_name','PaintTexture');tex.set_editor_property('texture',assets.load_asset('/Game/Art/Quaternius/Nature/Textures/T_Bark_NormalTree'));tex.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
nodes['Tex']=tex
shader=lib.create_material_expression(m,unreal.MaterialExpressionCustom);shader.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
inputs=[]
for name in nodes:
    i=unreal.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
shader.set_editor_property('inputs',inputs)
for name,node in nodes.items():assert lib.connect_material_expressions(node,'RGB' if name=='Tex' else '',shader,name),name
shader.set_editor_property('code','''
struct FPaint {
 float Hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
 float Noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
};
FPaint paint;
float noise=paint.Noise((P.xy+float2(P.z*.31,P.z*.19))/max(PaintScaleCm,5));
float3 radial=normalize(P-Center+float3(.01,.01,.01));
float3 normal=normalize(lerp(normalize(N),radial,CanopyNormalBlend));
float shade=dot(normal,normalize(L))*.5+.5+(noise-.5)*PaintBreakup;
float width=max(EdgeSoftness,.001);
float first=smoothstep(DarkThreshold-width,DarkThreshold+width,shade);
float second=smoothstep(LightThreshold-width,LightThreshold+width,shade);
float3 color=ToneCount<2.5?lerp(Dark,Bright,second):lerp(lerp(Dark,Middle,first),Bright,second);
float patch=step(.61,noise)-step(noise,.32);
color*=1+patch*PaintPatchStrength;
float luminance=dot(Tex,float3(.2126,.7152,.0722));
color*=lerp(1,clamp(luminance*2.5,.7,1.25),TextureDetailStrength);
color*=lerp(float3(1,1,1),Tex*2,TextureColorStrength);
return max(color,0);
''')
# Compensate camera exposure, so hand-authored palette values remain usable at EV13.
eye=lib.create_material_expression(m,unreal.MaterialExpressionEyeAdaptation)
divide=lib.create_material_expression(m,unreal.MaterialExpressionDivide)
assert lib.connect_material_expressions(shader,'',divide,'A');assert lib.connect_material_expressions(eye,'',divide,'B')
assert lib.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
assert lib.connect_material_property(tex,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
for name,value,prop in [('Roughness',.98,unreal.MaterialProperty.MP_ROUGHNESS),('Metallic',0,unreal.MaterialProperty.MP_METALLIC),('Specular',0,unreal.MaterialProperty.MP_SPECULAR)]:
    node=scalar(name,value);lib.connect_material_property(node,'',prop)
lib.recompile_material(m);assert assets.save_loaded_asset(m)

def instance(name,texture,colors,values):
    path=DEST+'/'+name
    mi=assets.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    lib.set_material_instance_parent(mi,m);lib.update_material_instance(mi)
    lib.set_material_instance_texture_parameter_value(mi,'PaintTexture',assets.load_asset(texture))
    for key,col in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(mi,key,unreal.LinearColor(*col,1))
    for key,value in values.items():lib.set_material_instance_scalar_parameter_value(mi,key,value)
    assert assets.save_loaded_asset(mi);return mi

bark=instance('MI_L1_Cel_Bark','/Game/Art/Quaternius/Nature/Textures/T_Bark_NormalTree',[(.56,.38,.16),(.33,.22,.105),(.18,.135,.08)],{'ToneCount':3,'CanopyNormalBlend':0,'PaintScaleCm':40,'TextureDetailStrength':.12})
leaves=instance('MI_L1_Cel_Leaves_3Tone','/Game/Art/Quaternius/Nature/Textures/T_Leaves_NormalTree_C',[(.32,.48,.08),(.12,.26,.035),(.045,.12,.02)],{'ToneCount':3,'CanopyNormalBlend':.45,'PaintScaleCm':110,'TextureDetailStrength':0,'PaintBreakup':.42,'DarkThreshold':.56,'LightThreshold':.80,'EdgeSoftness':.008})
leaves2=instance('MI_L1_Cel_Leaves_2Tone','/Game/Art/Quaternius/Nature/Textures/T_Leaves_NormalTree_C',[(.32,.48,.08),(.12,.26,.035),(.07,.17,.03)],{'ToneCount':2,'CanopyNormalBlend':.45,'PaintScaleCm':110,'TextureDetailStrength':0,'PaintBreakup':.42,'LightThreshold':.74,'EdgeSoftness':.008})
logmat=instance('MI_L1_Cel_LogSpiral','/Game/Art/L1/Supplement/Textures/T_L1Supp_long_wood',[(.65,.53,.25),(.43,.32,.16),(.25,.19,.11)],{'ToneCount':3,'CanopyNormalBlend':0,'TextureColorStrength':.9,'TextureDetailStrength':0,'PaintScaleCm':35})

baseline_path=OUT/'material-baseline.json';baseline=json.loads(baseline_path.read_text(encoding='utf-8')) if baseline_path.exists() else {}
selected=[]
for a in actors:
    label=a.get_actor_label();c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not label.startswith('WaterwheelGarden_CommonTree_'):continue
    if label not in baseline:baseline[label]=[c.get_material(i).get_path_name() for i in range(len(c.static_mesh.static_materials))]
    for i,slot in enumerate(c.static_mesh.static_materials):
        key=str(slot.get_editor_property('imported_material_slot_name'))
        if key.startswith('Bark'):c.set_material(i,bark)
        elif key.startswith('Leaves'):c.set_material(i,leaves2 if len(selected)==3 else leaves)
    c.set_editor_property('affect_dynamic_indirect_lighting',False)
    c.set_editor_property('affect_distance_field_lighting',False)
    selected.append(dict(actor=label,tones=2 if len(selected)==3 else 3))
assert len(selected)==4,selected
baseline_path.write_text(json.dumps(baseline,indent=2),encoding='utf-8')

log=next((a for a in actors if a.get_actor_label()=='CelTest_LogSpiral'),None)
if not log:log=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(2210,-1690,25),unreal.Rotator(yaw=25))
log.set_actor_label('CelTest_LogSpiral');log.set_folder_path('L1_ArtTest/18_TreeCelTest');log.tags=[unreal.Name('L1TreeCelTest'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
c=log.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(assets.load_asset('/Game/Art/L1/Supplement/Meshes/Longwood/SM_L1Supp_Log'));c.set_material(0,logmat);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);log.set_actor_enable_collision(False);log.set_actor_scale3d(unreal.Vector(.7,.7,.7));c.set_editor_property('affect_dynamic_indirect_lighting',False);c.set_editor_property('affect_distance_field_lighting',False)
import sys
sys.path.insert(0,str(ROOT/'Scripts'))
from L1WaterwheelTerrainProfile import height
log.set_actor_location(unreal.Vector(2210,-1690,height(2210,-1690)-3),False,False)
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert editor.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
report=dict(selected_trees=selected,log_actor=log.get_actor_label(),material=m.get_path_name(),light_direction=light,protected_actors=len(protected),formal_unchanged=True,mode='Unlit palette from normals and captured main-light direction; no received dynamic shadow quantization',spiral='existing painted long wood.png',noise='low-frequency world-space value noise; quantized patches',shared_source_materials_changed=False)
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('TREE_CEL_TEST_OK '+json.dumps(report))
