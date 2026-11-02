import unreal,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors())
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z]
protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)};f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();m=ae.load_asset('/Game/Art/L1/Materials/Ground/M_L1_GrassSoilWet');mi=ae.load_asset('/Game/Art/L1/Materials/Ground/MI_L1_GroundSample');expr=unreal.MaterialEditingLibrary.get_material_expressions(m)
customs=[n for n in expr if isinstance(n,unreal.MaterialExpressionCustom) and 'distanceToWater' in n.get_editor_property('code')];assert len(customs)==3
params={}
for name,value in [('EdgeBreakupCm',65),('EdgeNoiseScaleCm',240),('TransitionWidthCm',55)]:
 n=next((n for n in expr if isinstance(n,unreal.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))==name),None)
 if not n:n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionScalarParameter)
 n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);params[name]=n
prefix='''struct FGroundNoise {
 float Hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
 float Value(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
};
FGroundNoise N;
float2 p=Pos.xy;
float large=N.Value(p/max(EdgeNoiseScaleCm,30));float small=N.Value(p/55+19);
float macro=(large-.5)*2;
float edge=((large-.5)*1.4+(small-.5)*.6)*EdgeBreakupCm;
float2 warp=float2(N.Value(p/350+31)-.5,N.Value(p/350+73)-.5)*EdgeBreakupCm;
float2 v=p+warp;
float boxDistance=min(min(v.x-Min.x,Max.x-v.x),min(v.y-Min.y,Max.y-v.y));
float patch=smoothstep(-30,180,boxDistance+edge*.7);
float pathX=1700+.15*(p.y+150);
float width=max(20,TransitionWidthCm);
float dirt=1-smoothstep(PathWidth-width,PathWidth+width,abs(p.x-pathX)+edge);
float river=max(0,p.x-400);
float2 q=abs(p-float2(1150,-800))-float2(475,700);
float canal=length(max(q,0))+min(max(q.x,q.y),0);
float distanceToWater=min(river,abs(canal));
float wet=1-smoothstep(WetWidth*.25,WetWidth,distanceToWater+edge*.6);
'''
for n in customs:
 code=n.get_editor_property('code');marker='float gl=' if 'float gl=' in code else 'float gr=' if 'float gr=' in code else 'float3 n=';tail=code[code.index(marker):];arr=list(n.get_editor_property('inputs'));existing={str(x.get_editor_property('input_name')) for x in arr}
 for key in params:
  if key not in existing:x=unreal.CustomInput();x.set_editor_property('input_name',key);arr.append(x)
 n.set_editor_property('inputs',arr)
 for key,node in params.items():unreal.MaterialEditingLibrary.connect_material_expressions(node,'',n,key)
 n.set_editor_property('code',prefix+tail)
unreal.MaterialEditingLibrary.recompile_material(m);ae.save_loaded_asset(m)
# Existing decorative color patches must use the same world-space blend, so their silhouettes no longer form separate color islands.
patched=[]
for a in actors:
 label=a.get_actor_label();v=a.get_actor_location()
 if label.startswith(('ShoreSample_GrassPatch','Sightline_PathPatch','TerrainRelief_InnSoil')) and 250<v.x<2350 and -1800<v.y<100:
  c=a.get_component_by_class(unreal.StaticMeshComponent);assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION;c.set_material(0,mi);patched.append(label)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected);assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/GroundMasks';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(material=m.get_path_name(),edge_breakup_cm=65,noise_scale_cm=240,transition_halfwidth_cm=55,rebound_color_patches=patched,protected_actors=len(protected),formal_unchanged=True),indent=2),encoding='utf-8')
