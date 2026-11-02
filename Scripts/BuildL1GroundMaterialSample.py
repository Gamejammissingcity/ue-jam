import unreal,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);at=unreal.AssetToolsHelpers.get_asset_tools();assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z]
actors=list(s.get_all_level_actors());protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)};f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest()
folder='/Game/Art/L1/Materials/Ground';name='M_L1_GrassSoilWet';assert not ae.does_asset_exist(folder+'/'+name),'Already created'
m=at.create_asset(name,folder,unreal.Material,unreal.MaterialFactoryNew())
def vector(name,val):
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionVectorParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',unreal.LinearColor(*val,1));return n
def scalar(name,val):
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',val);return n
nodes={'Grass':vector('GrassColor',(.14,.22,.065)),'Soil':vector('SoilColor',(.28,.17,.075)),'Wet':vector('WetSoilColor',(.095,.065,.035)),'Outside':vector('ExistingGroundColor',(.27,.18,.10)),'Min':vector('SampleMin',(250,-1800,0)),'Max':vector('SampleMax',(2350,100,0)),'WetWidth':scalar('WetBandWidth',170),'PathWidth':scalar('PathHalfWidth',170),'GrassR':scalar('GrassRoughness',.9),'SoilR':scalar('SoilRoughness',.88),'WetR':scalar('WetRoughness',.65)}
pos=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionWorldPosition)
mask='''float2 p=Pos.xy;
float macro=sin(p.x*.0037+sin(p.y*.0021))*sin(p.y*.0043)+.4*sin(p.x*.012+p.y*.008);
float detail=sin(p.x*.12)*sin(p.y*.095);
float patch=smoothstep(Min.x,Min.x+200,p.x)*(1-smoothstep(Max.x-250,Max.x,p.x))*smoothstep(Min.y,Min.y+250,p.y)*(1-smoothstep(Max.y-250,Max.y,p.y));
float pathX=1700+.15*(p.y+150);
float dirt=1-smoothstep(PathWidth-45,PathWidth+70,abs(p.x-pathX)+macro*35);
float river=max(0,p.x-400);
float2 q=abs(p-float2(1150,-800))-float2(475,700);
float canal=length(max(q,0))+min(max(q.x,q.y),0);
float distanceToWater=min(river,abs(canal));
float wet=1-smoothstep(WetWidth*.25,WetWidth,distanceToWater+macro*24);
'''
def custom(output,code):
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionCustom);n.set_editor_property('output_type',output);inputs=[]
 for key in ['Pos']+list(nodes):
  inp=unreal.CustomInput();inp.set_editor_property('input_name',key);inputs.append(inp)
 n.set_editor_property('inputs',inputs);n.set_editor_property('code',mask+code)
 unreal.MaterialEditingLibrary.connect_material_expressions(pos,'',n,'Pos')
 for key,v in nodes.items():unreal.MaterialEditingLibrary.connect_material_expressions(v,'',n,key)
 return n
color=custom(unreal.CustomMaterialOutputType.CMOT_FLOAT3,'float3 c=lerp(Grass,Soil,dirt);c=lerp(c,Wet,wet);c*=1+macro*.055+detail*.012;return lerp(Outside,c,patch);')
rough=custom(unreal.CustomMaterialOutputType.CMOT_FLOAT1,'return lerp(.88,lerp(lerp(GrassR,SoilR,dirt),WetR,wet),patch);')
assert unreal.MaterialEditingLibrary.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR);assert unreal.MaterialEditingLibrary.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS);unreal.MaterialEditingLibrary.recompile_material(m);ae.save_loaded_asset(m)
mi=at.create_asset('MI_L1_GroundSample',folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());unreal.MaterialEditingLibrary.set_material_instance_parent(mi,m);ae.save_loaded_asset(mi)
target=next(a for a in actors if a.actor_has_tag('GrayboxFallbackVisual') and 'EastBank' in a.get_actor_label());c=target.get_component_by_class(unreal.StaticMeshComponent);old=c.get_material(0).get_path_name();assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION;c.set_material(0,mi)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected);assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/GroundSample';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(material=m.get_path_name(),instance=mi.get_path_name(),actor=target.get_actor_label(),previous_material=old,sample_bounds_cm=[250,-1800,2350,100],protected_actors=len(protected),formal_unchanged=True,procedural_no_new_textures=True),indent=2),encoding='utf-8')
