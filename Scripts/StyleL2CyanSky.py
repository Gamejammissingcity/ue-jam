"""L2 independent cyan painted sky; no changes to L1 shared materials."""
import unreal as u,json,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
l1=root/'Content/Art/L1/Materials/StylizedSky/M_L1_PaintedSky.uasset';sourcehash=hashlib.sha256(l1.read_bytes()).hexdigest()
backup=root/'Artifacts/L2_before_cyan_sky.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return ([round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]],a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)])
protected={a.get_name():sig(a) for a in actors}
path='/Game/Art/L2/Sky/M_L2_CyanPaintedSky'
m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_L2_CyanPaintedSky','/Game/Art/L2/Sky',u.Material,u.MaterialFactoryNew())
lib.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True);m.set_editor_property('is_sky',True)
wp=lib.create_material_expression(m,u.MaterialExpressionCameraVectorWS,-700,0)
bright=lib.create_material_expression(m,u.MaterialExpressionScalarParameter,-700,200);bright.set_editor_property('parameter_name','SkyLuminance');bright.set_editor_property('default_value',10000)
code=lib.create_material_expression(m,u.MaterialExpressionCustom,-300,0);code.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
inputs=[]
for name in ['Position','Luminance']:
 i=u.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
code.set_editor_property('inputs',inputs)
hlsl='''float3 d=normalize(-Position);float h=saturate(d.z);
float3 sky=lerp(float3(.62,.82,.91),float3(.24,.68,.87),smoothstep(0,.30,h));
sky=lerp(sky,float3(.10,.46,.73),smoothstep(.22,1,h));
float broad=0;float detail=0;
'''
# Seamless spherical noise: broad cloud masses with finer scalloped silhouettes.
for scale,weight,dest in [(4.2,.76,'broad'),(8.4,.24,'broad'),(19,.7,'detail'),(38,.3,'detail')]:
 hlsl+='{float3 p=d*float3(%f,%f,%f)+float3(12.4,3.1,8.7);float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);\n'%(scale,scale,scale*1.5)
 for z in range(2):
  for y in range(2):
   for x in range(2):hlsl+='float n%d%d%d=frac(sin(dot(i+float3(%d,%d,%d),float3(127.1,311.7,74.7)))*43758.5453);\n'%(x,y,z,x,y,z)
 hlsl+='float v=lerp(lerp(lerp(n000,n100,f.x),lerp(n010,n110,f.x),f.y),lerp(lerp(n001,n101,f.x),lerp(n011,n111,f.x),f.y),f.z);%s+=v*%f;}\n'%(dest,weight)
hlsl+='''float field=broad+(detail-.5)*.13;
float mask=smoothstep(.48,.56,field)*smoothstep(.015,.10,h);
float body=smoothstep(.52,.74,field);
float sunlit=saturate(body*.65+h*.40+detail*.20);
float3 cloud=lerp(float3(.61,.74,.85),float3(1.0,.97,.89),smoothstep(.18,.78,sunlit));
// Soft color plateaus keep the clouds painted rather than photorealistic.
cloud=lerp(cloud,float3(1.0,.985,.94),smoothstep(.65,.82,field)*.35);
return lerp(sky,cloud,mask*.97)*Luminance;'''
code.set_editor_property('code',hlsl);code.set_editor_property('description','Cyan gradient / broad scalloped painted clouds / cool blue undersides')
assert lib.connect_material_expressions(wp,'',code,'Position');assert lib.connect_material_expressions(bright,'',code,'Luminance');assert lib.connect_material_property(code,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
lib.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m)
sky=next(a for a in actors if a.actor_has_tag('L2PaintedSky'));sky.static_mesh_component.set_editor_property('disallow_nanite',True);sky.static_mesh_component.set_material(0,m);sky.set_actor_label('L2_CyanPaintedSky')
fog=next(a for a in actors if isinstance(a,u.ExponentialHeightFog));c=fog.get_component_by_class(u.ExponentialHeightFogComponent)
for k,v in [('fog_inscattering_luminance',u.LinearColor(.45,.68,.82,1)),('fog_density',.004),('start_distance',3500),('fog_max_opacity',.65),('fog_cutoff_distance',200000)]:c.set_editor_property(k,v)
for a in actors:assert sig(a)==protected[a.get_name()],a.get_actor_label()
assert hashlib.sha256(l1.read_bytes()).hexdigest()==sourcehash
assert ls.save_current_level()
out=root/'SourceArt/L2/Sky';out.mkdir(parents=True,exist_ok=True);(out/'CyanPaintedSky.hlsl').write_text(hlsl,encoding='utf8')
report=dict(material=path,luminance=10000,cloud_style='Broad spherical procedural painted clouds, blue-gray underside, warm white highlight',fog_color_linear=[.45,.68,.82],fog_density=.004,fog_start_cm=3500,protected_actors=len(protected),l1_material_unchanged=True,gameplay_and_collision_unchanged=True,lights_and_exposure_unchanged=True)
(root/'Artifacts/L2-cyan-sky-report.json').write_text(json.dumps(report,indent=2),encoding='utf8');u.log('L2_CYAN_SKY_OK '+str(report))


