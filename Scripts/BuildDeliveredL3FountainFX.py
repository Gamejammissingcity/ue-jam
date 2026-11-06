import unreal as u,math,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();OUT=R/'SourceArt/L3/DeliveredPack20261106';meshes=OUT/'FXSources';meshes.mkdir(exist_ok=True);BASE='/Game/Art/L3/DeliveredPack20261106/FX';tools=u.AssetToolsHelpers.get_asset_tools()
def norm(v):return v/max(.000001,math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z))
def tubes(name,paths,sides=6,steps=20):
 verts=[];uvs=[];faces=[]
 for fn,radius in paths:
  start=len(verts)
  for j in range(steps+1):
   t=j/steps;p=fn(t);a=fn(max(0,t-.001));b=fn(min(1,t+.001));tangent=norm(u.Vector(*(b[i]-a[i] for i in range(3))));ref=u.Vector(0,1,0);n=norm(u.MathLibrary.cross_vector_vector(tangent,ref));bn=norm(u.MathLibrary.cross_vector_vector(tangent,n))
   for k in range(sides):
    angle=k*math.tau/sides;off=n*(math.cos(angle)*radius)+bn*(math.sin(angle)*radius);verts.append((p[0]+off.x,-p[1]-off.y,p[2]+off.z));uvs.append((k/sides,1-t))
  for j in range(steps):
   for k in range(sides):
    a=start+j*sides+k;b=start+j*sides+(k+1)%sides;c=b+sides;d=a+sides;faces.extend([(a,b,c),(a,c,d)])
 path=meshes/(name+'.obj');path.write_text('\n'.join(['o '+name]+['v %.6f %.6f %.6f'%p for p in verts]+['vt %.6f %.6f'%p for p in uvs]+['f '+' '.join(str(i+1)+'/'+str(i+1) for i in f) for f in faces]),encoding='ascii');task=u.AssetImportTask();task.filename=str(path);task.destination_path=BASE;task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True;opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;task.options=opt;tools.import_asset_tasks([task]);return task.imported_object_paths[0]
sx=760/3315.14453125;sz=500/1869.1067810058594;cx=(-381.7379+304.692138671875)*sx;cy=(-2280.2998+2249.8458251953125)*sx;upper=(1043.1+417.302948)*sz;middle=(567.1+417.302948)*sz
jets=[];up=[];low=[];splash=[]
for i in range(4):
 angle=i*math.pi/2;jets.append((lambda t,a=angle:(cx+math.cos(a)*40*t,cy+math.sin(a)*40*t,500+340*t*(1-t)-(500-upper)*t),2.4))
for i in range(8):
 a=i*math.pi/4;up.append((lambda t,a=a:(cx+math.cos(a)*(62+38*t),cy+math.sin(a)*(62+38*t),upper-(upper-middle)*t*t),3));low.append((lambda t,a=a:(cx*(1-t)+math.cos(a)*(134+131*t),cy*(1-t)+math.sin(a)*(134+131*t),middle-(middle-22.5)*t*t),4))
 for j in range(3):
  b=a+(j-1)*.28;splash.append((lambda t,a=a,b=b:(math.cos(a)*265+math.cos(b)*25*t,math.sin(a)*265+math.sin(b)*25*t,24.5+60*t*(1-t)),.8))
paths=dict(Jets=tubes('SM_DeliveredFountainJets',jets),UpperFall=tubes('SM_DeliveredFountainUpperFall',up),LowerFall=tubes('SM_DeliveredFountainLowerFall',low),Splash=tubes('SM_DeliveredFountainSplash',splash,4,8));(OUT/'fx-layout.json').write_text(json.dumps(dict(meshes=paths,tier_center=[cx,cy],upper_water_z=upper,middle_water_z=middle,base_water_low_z=22.5,body_scale=[sx,sx,sz],body_height=500,body_width=760),indent=2));u.log('DELIVERED_FOUNTAIN_FX_READY')
