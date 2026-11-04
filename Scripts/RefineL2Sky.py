"""Second L2 sky pass: sculpted cloud groups and thin distant clouds."""
import unreal as u,math,json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/Sky';out.mkdir(parents=True,exist_ok=True)
# Analytic cloud silhouettes avoid hash-noise discontinuities and create a legible painted underside.
hlsl='''float3 d=normalize(-Position);float h=saturate(d.z);
float3 sky=lerp(float3(.62,.82,.94),float3(.20,.63,.86),smoothstep(0,.38,h));
sky=lerp(sky,float3(.105,.39,.68),smoothstep(.30,1,h));
float mask=0;float light=0;float farMask=0;
'''
for layer in range(2):
 for i in range(8 if layer==0 else 12):
  count=8 if layer==0 else 12;angle=(i+.38*layer)*math.tau/count
  elevation=(.29+.14*math.sin(i*2.31)+.20*(i%3==0)) if layer==0 else .09+.035*math.sin(i*1.7)
  center=(math.cos(angle)*math.cos(elevation),math.sin(angle)*math.cos(elevation),math.sin(elevation))
  tangent=(-math.sin(angle),math.cos(angle),0);up=(-math.cos(angle)*math.sin(elevation),-math.sin(angle)*math.sin(elevation),math.cos(elevation))
  width=(.20+.065*math.sin(i*1.4)) if layer==0 else .115
  height=(.065+.018*math.cos(i*2.1)) if layer==0 else .018
  hlsl+='{float3 c=float3(%.7f,%.7f,%.7f);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(%.7f,%.7f,0));float y=dot(d,float3(%.7f,%.7f,%.7f));float body=-10;\n'%(*center,*tangent[:2],*up)
  for j,(xx,yy,sx,sy) in enumerate([(-.66,0,.48,.63),(-.24,.25,.57,.96),(.22,.34,.53,1.13),(.67,.03,.45,.68),(0,-.20,.86,.53)]):
   hlsl+='body=max(body,1-length(float2((x-(%.7f))/%.7f,(y-(%.7f))/%.7f)));\n'%(xx*width,sx*width,yy*height,sy*height)
  hlsl+='float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;\n'
  if layer==0:
   hlsl+='float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}\n'
  else:hlsl+='farMask=max(farMask,a);}\n'
hlsl+='''sky=lerp(sky,float3(.83,.88,.94),farMask*.65);
float3 cloud=lerp(float3(.48,.64,.80),float3(1.0,.975,.91),light);
cloud=lerp(cloud,float3(1,.99,.96),smoothstep(.72,1,light)*.25);
return lerp(sky,cloud,mask*.96)*Luminance;'''
(out/'RefinedPaintedSky.hlsl').write_text(hlsl,encoding='utf8')
# Reuse the independent material setup and invariants from pass one, replacing only its cloud function.
source=(root/'Scripts/StyleL2CyanSky.py').read_text(encoding='utf-8-sig')
start=source.index("hlsl='''");end=source.index("code.set_editor_property('code',hlsl)")
source=source[:start]+"hlsl=(root/'SourceArt/L2/Sky/RefinedPaintedSky.hlsl').read_text(encoding='utf8')\n"+source[end:]
source=source.replace("'Broad spherical procedural painted clouds, blue-gray underside, warm white highlight'","'Layered sculpted cloud groups, warm tops, cool flat undersides and thin distant clouds'")
exec(compile(source,'StyleL2CyanSky-refined','exec'))
# Log large meshes to identify any remaining overlapping sky shells.
for a in sub.get_all_level_actors():
 c=a.get_component_by_class(u.StaticMeshComponent)
 if c and c.static_mesh:
  b,e=a.get_actor_bounds(False)
  if max(e.x,e.y,e.z)>150000:u.log('L2_SKY_LARGE_MESH '+a.get_actor_label()+' '+c.static_mesh.get_path_name())
u.log('L2_REFINED_SKY_OK')



