"""Unify visible natural dressing and both PCG spawners in the L1 art test."""
import hashlib
import json
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/NatureCelStyle';OUT.mkdir(parents=True,exist_ok=True)
DEST='/Game/Art/L1/Materials/NatureCel'
editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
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
parent_path=DEST+'/M_L1_NatureCel'
parent=assets.load_asset(parent_path) if assets.does_asset_exist(parent_path) else assets.duplicate_asset('/Game/Art/L1/Materials/TreeCelTest/M_L1_CelPainted',parent_path)
lib.set_material_usage(parent,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);lib.recompile_material(parent);assets.save_loaded_asset(parent)

def instance(name,base,colors=None,values=None,texture=None):
    path=DEST+'/'+name
    mi=assets.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    lib.set_material_instance_parent(mi,base);lib.update_material_instance(mi)
    lib.set_material_instance_vector_parameter_value(mi,'LightDirection',unreal.LinearColor(*light,1))
    if colors:
        for key,col in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(mi,key,unreal.LinearColor(*col,1))
    for key,value in (values or {}).items():lib.set_material_instance_scalar_parameter_value(mi,key,value)
    if texture:lib.set_material_instance_texture_parameter_value(mi,'PaintTexture',texture)
    assert assets.save_loaded_asset(mi);return mi

manifest=json.loads((ROOT/'SourceArt/Quaternius/StylizedNatureMegaKit/import-manifest.json').read_text(encoding='utf-8'))
natural={}
for key,info in manifest['materials'].items():
    values=dict(ToneCount=3,CanopyNormalBlend=0,TextureColorStrength=0,TextureDetailStrength=.10,PaintBreakup=.10,PaintPatchStrength=.07,PaintScaleCm=65,DarkThreshold=.40,LightThreshold=.72,EdgeSoftness=.012)
    if key.startswith('Bark'):
        colors=[(.56,.38,.16),(.33,.22,.105),(.18,.135,.08)]
    elif key.startswith('Leaves_'):
        colors=[(.32,.48,.08),(.12,.26,.035),(.045,.12,.02)]
        values.update(CanopyNormalBlend=.45,PaintScaleCm=110,PaintBreakup=.42,DarkThreshold=.56,LightThreshold=.80,TextureDetailStrength=0,EdgeSoftness=.008)
    elif key in ['Grass','Leaves']:
        colors=[(.24,.37,.055),(.135,.25,.035),(.065,.14,.025)]
        values.update(PaintBreakup=.24,PaintScaleCm=70,LightThreshold=.76,TextureDetailStrength=.06)
    elif key=='Flowers':
        colors=[(.70,.58,.46),(.48,.35,.32),(.28,.20,.22)]
        values.update(TextureColorStrength=.9,TextureDetailStrength=0,PaintScaleCm=30)
    else:
        colors=[(.40,.43,.30),(.25,.29,.20),(.13,.18,.13)]
        values.update(PaintScaleCm=125,PaintBreakup=.15,TextureDetailStrength=.08)
    texture=assets.load_asset('/Game/Art/Quaternius/Nature/Textures/T_'+Path(info['texture']).stem);assert texture,key
    natural[key]=instance('MI_Nature_'+key,parent,colors,values,texture)
far_rock=instance('MI_Nature_FarRidge',parent,[(.38,.45,.35),(.28,.35,.28),(.19,.27,.23)],dict(ToneCount=3,CanopyNormalBlend=0,TextureDetailStrength=0,TextureColorStrength=0,PaintBreakup=.08,PaintScaleCm=900,DarkThreshold=.35,LightThreshold=.70),assets.load_asset('/Game/Art/Quaternius/Nature/Textures/T_Rocks_Diffuse'))

# The ground retains route and wet-bank masks, with broad procedural paint patches.
ground_path=DEST+'/M_L1_GroundCel'
ground_parent=assets.load_asset(ground_path) if assets.does_asset_exist(ground_path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_L1_GroundCel',DEST,unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(ground_parent);ground_parent.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);ground_parent.set_editor_property('two_sided',True)

def scalar(name,value):
    n=lib.create_material_expression(ground_parent,unreal.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);return n

def vector(name,value):
    n=lib.create_material_expression(ground_parent,unreal.MaterialExpressionVectorParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',unreal.LinearColor(*value,1));return n

nodes={'P':lib.create_material_expression(ground_parent,unreal.MaterialExpressionWorldPosition),'N':lib.create_material_expression(ground_parent,unreal.MaterialExpressionVertexNormalWS),'L':vector('LightDirection',light),'Grass':vector('GrassColor',(.16,.28,.045)),'Soil':vector('SoilColor',(.36,.235,.105)),'Wet':vector('WetColor',(.15,.105,.055)),'Mode':scalar('GroundMode',0),'PatchSize':scalar('PatchSizeCm',250),'PathWidth':scalar('PathHalfWidthCm',145),'WetWidth':scalar('WetWidthCm',115)}
shader=lib.create_material_expression(ground_parent,unreal.MaterialExpressionCustom);shader.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
inputs=[]
for key in nodes:
    inp=unreal.CustomInput();inp.set_editor_property('input_name',key);inputs.append(inp)
shader.set_editor_property('inputs',inputs)
for key,node in nodes.items():assert lib.connect_material_expressions(node,'',shader,key)
shader.set_editor_property('code','''
struct FGroundPaint {
 float Hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
 float Noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
 float Segment(float2 p,float2 a,float2 b){float2 d=b-a;float t=saturate(dot(p-a,d)/max(dot(d,d),1));return length(p-a-d*t);}
};
FGroundPaint paint;float2 p=P.xy;
float noise=paint.Noise(p/max(PatchSize,30));float small=paint.Noise(p/75+13);
float edge=(noise-.5)*90+(small-.5)*25;
float distance=100000;
if(p.x>0){
 distance=min(distance,paint.Segment(p,float2(2350,1700),float2(2350,1350)));
 distance=min(distance,paint.Segment(p,float2(2350,1350),float2(1800,1000)));
 distance=min(distance,paint.Segment(p,float2(1800,1000),float2(1100,600)));
 distance=min(distance,paint.Segment(p,float2(1100,600),float2(1700,-150)));
 distance=min(distance,paint.Segment(p,float2(1700,-150),float2(1650,-1150)));
}else{
 distance=min(distance,paint.Segment(p,float2(-1100,600),float2(-1450,-450)));
 distance=min(distance,paint.Segment(p,float2(-1450,-450),float2(-2150,-1450)));
 distance=min(distance,paint.Segment(p,float2(-2150,-1450),float2(-2350,-1800)));
}
float playable=(abs(p.x)<3100&&abs(p.y)<2200)?1:0;
float dirt=(1-smoothstep(PathWidth-25,PathWidth+45,distance+edge))*playable;
float river=abs(abs(p.x)-400);
float2 q=abs(p-float2(1150,-800))-float2(475,700);
float canal=abs(length(max(q,0))+min(max(q.x,q.y),0));
float wet=(1-smoothstep(20,WetWidth,min(river,canal)+edge*.45))*playable;
float3 base=Mode>1.5?Soil:Grass;
if(Mode>.5&&Mode<1.5){base=lerp(base,Soil,dirt);base=lerp(base,Wet,wet);}
float patch=step(.65,noise)-step(noise,.28);base*=1+patch*.085;
float shade=dot(normalize(N),normalize(L))*.5+.5+(noise-.5)*.16;
float band=step(.42,shade)+step(.76,shade);
float factor=band<.5?.70:(band<1.5?.88:1.0);
return max(base*factor,0);
''')
eye=lib.create_material_expression(ground_parent,unreal.MaterialExpressionEyeAdaptation);divide=lib.create_material_expression(ground_parent,unreal.MaterialExpressionDivide)
assert lib.connect_material_expressions(shader,'',divide,'A');assert lib.connect_material_expressions(eye,'',divide,'B');assert lib.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
lib.recompile_material(ground_parent);assert assets.save_loaded_asset(ground_parent)
grounds={0:instance('MI_Ground_Meadow',ground_parent,values={'GroundMode':0}),1:instance('MI_Ground_Playable',ground_parent,values={'GroundMode':1}),2:instance('MI_Ground_Soil',ground_parent,values={'GroundMode':2})}

baseline_path=OUT/'baseline.json';baseline=json.loads(baseline_path.read_text(encoding='utf-8')) if baseline_path.exists() else {}
changed=[]
ground_names={'M_Shore_Grass','M_OuterMeadow','M_Shore_Soil','MI_Ground','MI_L1_GroundSample','MI_Waterwheel_Ground','MI_WaterwheelTerrain'}
def visible(a,c):return c.get_editor_property('visible') and not a.get_editor_property('hidden')

def apply_component(a,c):
    if not c.static_mesh or not visible(a,c) or a.get_name() in protected:return
    label=a.get_actor_label();path=c.static_mesh.get_path_name();key=a.get_name()+'/'+c.get_name()
    before=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(len(c.static_mesh.static_materials))]
    applied=[]
    if path.startswith('/Game/Art/Quaternius/Nature/Meshes/'):
        ridge=label.startswith(('Background_Ridge','LandscapePolish_FarRidge'))
        for i,slot in enumerate(c.static_mesh.static_materials):
            name=str(slot.get_editor_property('imported_material_slot_name'))
            if name not in natural:name=str(slot.get_editor_property('material_slot_name'))
            assert name in natural,(label,name)
            material=far_rock if ridge else natural[name];c.set_material(i,material);applied.append(material.get_path_name())
    else:
        for i,old in enumerate(before):
            name=old.split('.')[-1]
            if name not in ground_names and not old.startswith(DEST+'/MI_Ground_'):continue
            mode=1 if name=='MI_Ground_Playable' or label.startswith(('Render_EastBank','Render_WestBank','WaterwheelTerrain_','ShoreSample_GrassPatch','Sightline_PathPatch')) else 2 if name in ['M_Shore_Soil','MI_Ground_Soil'] else 0
            c.set_material(i,grounds[mode]);applied.append(grounds[mode].get_path_name())
    if applied:
        if key not in baseline:baseline[key]=dict(actor=label,materials=before,indirect=c.get_editor_property('affect_dynamic_indirect_lighting'),distance_field=c.get_editor_property('affect_distance_field_lighting'))
        c.set_editor_property('affect_dynamic_indirect_lighting',False);c.set_editor_property('affect_distance_field_lighting',False)
        changed.append(dict(actor=label,component=c.get_name(),mesh=path,materials=applied))

for a in actors:
    for c in a.get_components_by_class(unreal.StaticMeshComponent):apply_component(a,c)

pcg=[];expected=0
for graph_name,volume_name in [('PCG_L1_Grass_FromTemplate','PCG_L1_BankGrass'),('PCG_L1_WaterwheelGarden','PCG_L1_WaterwheelGarden')]:
    graph=assets.load_asset('/Game/Art/L1/PCG/'+graph_name)
    settings=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGCreatePointsSettings));count=len(settings.get_editor_property('points_to_create'));expected+=count
    spawn=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGStaticMeshSpawnerSettings));selector=spawn.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'))
    for entry in entries:
        d=entry.get_editor_property('descriptor');mesh=d.get_editor_property('static_mesh');overrides=[]
        for slot in mesh.static_materials:
            key=str(slot.get_editor_property('imported_material_slot_name'));assert key in natural,key;overrides.append(natural[key])
        d.set_editor_property('override_materials',overrides);entry.set_editor_property('descriptor',d)
    selector.set_editor_property('mesh_entries',entries);assert assets.save_loaded_asset(graph)
    next(a for a in actors if a.get_actor_label()==volume_name).get_component_by_class(unreal.PCGComponent).generate_local(True)
    pcg.append(dict(graph=graph_name,points=count))
baseline_path.write_text(json.dumps(baseline,indent=2),encoding='utf-8')
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
start=time.monotonic()
def finish(dt):
    if time.monotonic()-start<24:return
    unreal.unregister_slate_post_tick_callback(handle)
    instance_count=0;components=0;uncovered=[]
    for a in scene.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.static_mesh or not visible(a,c):continue
            path=c.static_mesh.get_path_name()
            if path.startswith('/Game/Art/Quaternius/Nature/Meshes/'):
                assert all(c.get_material(i).get_path_name().startswith(DEST+'/') for i in range(len(c.static_mesh.static_materials))),(a.get_actor_label(),path)
                c.set_editor_property('affect_dynamic_indirect_lighting',False);c.set_editor_property('affect_distance_field_lighting',False)
            if isinstance(c,unreal.InstancedStaticMeshComponent) and c.get_instance_count():
                instance_count+=c.get_instance_count();components+=1
            for i in range(len(c.static_mesh.static_materials)):
                old=c.get_material(i)
                if old and old.get_name() in ground_names:uncovered.append([a.get_actor_label(),old.get_path_name()])
    assert not uncovered,uncovered
    assert instance_count==expected,(instance_count,expected)
    assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
    assert editor.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    report=dict(changed_components=len(changed),changed_actors=len({x['actor'] for x in changed}),category_counts={name:sum(name in x['mesh'] for x in changed) for name in ['SM_CommonTree','SM_Rock','SM_Bush','SM_Grass','SM_Fern','SM_Plant','SM_Flower','SM_Clover']},grass_instances=instance_count,grass_components=components,pcg=pcg,protected_actors=len(protected),formal_unchanged=True,formal_sha256=formal_hash,uncovered_ground_materials=uncovered,records=changed,shading='Unlit three-band directional simulation; no received dynamic shadow quantization')
    (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('L1_NATURE_CEL_OK '+str(len(changed)))
    if globals().get('CAPTURE_NATURE',False):
        p=ROOT/'Artifacts/CaptureNatureCelPIE.py';exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
    else:unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(finish)
