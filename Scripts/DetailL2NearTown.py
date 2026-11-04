"""PCG gable closures, near-facade detail and procedural stone-road edge blend."""
import unreal as u,json,math,time,traceback,random
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/DetailPass';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_near_detail_pass.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors());base='/Game/Art/L2/Detail';data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text());layout=json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text());d=json.loads((R/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text());source=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(source[source.index('def graph'):source.index('building=volume')])
base='/Game/Art/L2/Detail'
for a in actors:
 if a.actor_has_tag('L2NearDetail'):sub.destroy_actor(a)
def imp(name,verts,faces,uvs=None):
 uv=uvs or [(v[0]/200,v[2]/200) for v in verts];p=out/(name+'.obj');p.write_text(chr(10).join(['o '+name]+['v %.5f %.5f %.5f'%v for v in verts]+['vt %.5f %.5f'%v for v in uv]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces]))
 task=u.AssetImportTask();task.filename=str(p);task.destination_path=base+'/Meshes';task.destination_name=name;task.automated=True;task.save=True;task.replace_existing=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;task.options=opt;tools.import_asset_tasks([task]);assert task.imported_object_paths;return u.load_asset(task.imported_object_paths[0])
def matcopy(path,name):
 target=base+'/Materials/'+name;m=ae.load_asset(target) if ae.does_asset_exist(target) else ae.duplicate_asset(path,target)
 lib.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(m,only_if_is_dirty=False);return m
def solid(name,color):
 path=base+'/Materials/'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else tools.create_asset(name,base+'/Materials',u.Material,u.MaterialFactoryNew())
 if not lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR):
  c=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.constant=u.LinearColor(*color,1);lib.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR);v=lib.create_material_expression(m,u.MaterialExpressionConstant);v.r=.92;lib.connect_material_property(v,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);ae.save_loaded_asset(m)
 return m
wood=solid('M_Detail_DarkWood',(.13,.065,.025));green=solid('M_Detail_HerbalGreen',(.07,.22,.065));plaster=matcopy('/Game/Art/L2/Town/Materials/M_Town_Plaster0','M_Detail_GablePlaster')
def gable(name,w,dep,h,rh):
 verts=[]
 for y in [-dep/2,dep/2]:verts.extend([(-w/2,y,h),(w/2,y,h),(0,y,h+rh-12)])
 return imp(name,verts,[(1,2,3),(6,5,4)])
heights=[1080,900,1390,1580,1150,970,1250,1650];branches=[];capcount=0
allplacements=list(d['placements'])
for name in ['background-town-report.json','front-background-report.json','town-enclosure-report.json']:allplacements.extend(json.loads((R/'SourceArt/L2/PCGBuildings'/name).read_text())['placements'])
for mi in range(8):
 _,_,_,_,w,dep=layout[mi]
 if mi%4==3:w=min(w,620);dep=min(dep,700)
 mesh=gable('SM_GableCap%02d'%mi,w,dep,heights[mi],540 if mi%4==3 else 400);points=[]
 for p in allplacements:
  if p['template']!=mi:continue
  pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(p['x'],p['y'],p['z']),rotation=u.Rotator(pitch=0,yaw=p['yaw'],roll=0),scale=u.Vector(p['scale'],p['scale'],p['scale_z']));pt.density=1;pt.seed=8100+capcount;points.append(pt);capcount+=1
 branches.append((mesh,points,[plaster]))
# Pharmacy gables retain the open western gameplay entrance and attic landing.
pharm=gable('SM_PharmacyGableCaps',1570,2140,860,520);pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(975,150,0));pt.density=1;branches.append((pharm,[pt],[plaster]));capcount+=1
for a in actors:
 if a.get_actor_label().startswith('L2Town_House') and a.get_actor_label().endswith('_Base'):
  prefix=a.get_actor_label()[:-5];upper=next(x for x in actors if x.get_actor_label()==prefix+'_Upper');bb,e=a.get_actor_bounds(False);b,e2=upper.get_actor_bounds(False);yaw=a.get_actor_rotation().yaw;sc=a.get_actor_scale3d();w=sc.x*100;dep=sc.y*100;h=b.z+e2.z+40;mesh=gable('SM_Gable_'+prefix,w,dep,h,330);pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(bb.x,bb.y,-40),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0));pt.density=1;branches.append((mesh,[pt],[plaster]));capcount+=1
caps=volume('PCG_L2_GableClosures','L2PCGGableClosures',graph(base+'/PCG_L2_GableClosures',branches))
created=[]
def add(name,key,pos,size,yaw=0,mat=None):
 mesh=u.load_asset(data[key]['path'] if key in data else key);assert mesh,key;a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label('L2Detail_'+name);a.set_folder_path('L2/Art/NearFacadeDetail');a.tags=[u.Name('L2NearDetail')];c=a.static_mesh_component;c.set_static_mesh(mesh);e=mesh.get_bounds().box_extent;a.set_actor_scale3d(u.Vector(size[0]/max(e.x*2,.01),size[1]/max(e.y*2,.01),size[2]/max(e.z*2,.01)));b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-b,False,False);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,mat)
 created.append(a);return a
cube='/Engine/BasicShapes/Cube';window='/Game/Art/L2/Town/Meshes/SM_Window_Wide_Flat1';shutters='/Game/Art/L2/Town/Meshes/SM_WindowShutters_Wide_Flat_Open'
for y in [-600,0,1000]:
 add('PharmacyWindow',window,(164,y,700),(120,26,150),-90);add('PharmacyShutters',shutters,(145,y,700),(170,30,165),-90);add('PharmacySill',cube,(135,y,612),(90,185,16),0,wood)
add('PharmacyCanopy','Roof_RoundTiles_6x8',(45,500,330),(340,280,100),90)
for y in [350,650]:add('PharmacyPorchPost',cube,(-55,y,150),(24,24,300),0,wood)
add('HerbalSign',cube,(125,245,340),(16,135,95),0,wood);add('HerbalCrossV',cube,(112,245,340),(12,18,65),0,green);add('HerbalCrossH',cube,(110,245,340),(12,65,18),0,green)
for y in [300,950]:add('PharmacyLamp','Lantern_Wall',(130,y,260),(35,45,70),-90)
# Six near houses receive shutters, window boxes, supports and grouped doorstep props.
near=[]
for side in [-1,1]:near.extend(sorted([p for p in d['placements'] if p['y']*side>2000],key=lambda p:(p['x']+650)**2+p['y']**2)[:3])
for hi,p in enumerate(near):
 mi=p['template'];_,_,_,_,w,dep=layout[mi]
 if mi%4==3:w=min(w,620);dep=min(dep,700)
 xy=p['scale'];sz=p['scale_z'];ang=math.radians(p['yaw']);co=math.cos(ang);si=math.sin(ang)
 def pos(x,y,z):return (p['x']+xy*(x*co-y*si),p['y']+xy*(x*si+y*co),p['z']+z*sz)
 for j,x in enumerate([-w*.26,w*.26]):
  add('NearWindow',window,pos(x,-dep/2-25,180),(105*xy,24*xy,140*sz),p['yaw']);add('NearShutters',shutters,pos(x,-dep/2-42,180),(145*xy,30*xy,150*sz),p['yaw'])
  add('WindowBox',cube,pos(x,-dep/2-65,95),(135*xy,75*xy,32),p['yaw'],wood)
  for k in range(2):add('WindowHerb','Pot_1',pos(x+(k-.5)*55,-dep/2-70,127),(35,35,45),p['yaw'])
 add('NearLamp','Lantern_Wall',pos(w*.2,-dep/2-45,300),(30,40,60),p['yaw'])
# Masked world-space mud/moss ribbon crossing the stone-road edge; no new collision.
mp=base+'/Materials/M_RoadEdge_MudMoss';m=ae.load_asset(mp) if ae.does_asset_exist(mp) else tools.create_asset('M_RoadEdge_MudMoss',base+'/Materials',u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m);m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True)
uv=lib.create_material_expression(m,u.MaterialExpressionTextureCoordinate);wp=lib.create_material_expression(m,u.MaterialExpressionWorldPosition)
def custom(code,output,inputs):
 e=lib.create_material_expression(m,u.MaterialExpressionCustom);e.set_editor_property('output_type',output);ins=[]
 for name,node in inputs:
  i=u.CustomInput();i.set_editor_property('input_name',name);ins.append(i)
 e.set_editor_property('inputs',ins);e.set_editor_property('code',code)
 for name,node in inputs:assert lib.connect_material_expressions(node,'',e,name)
 return e
color=custom('float n=.5+.25*sin(P.x*.013+sin(P.y*.01))+.25*sin(P.y*.022);return lerp(float3(.19,.14,.075),float3(.11,.19,.055),smoothstep(.25,.8,n));',u.CustomMaterialOutputType.CMOT_FLOAT3,[('P',wp)])
mask=custom('float n=.5+.28*sin(P.x*.029+sin(P.y*.035))+.22*sin(P.y*.044);float u=UV.x+.17*sin(P.x*.016+sin(P.y*.017)*2)+.08*sin(P.y*.04);float edge=smoothstep(0,.25,u)*(1-smoothstep(.65,1,u));return edge*(.65+n*.35);',u.CustomMaterialOutputType.CMOT_FLOAT1,[('P',wp),('UV',uv)])
lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR);lib.connect_material_property(mask,'',u.MaterialProperty.MP_OPACITY_MASK);rough=lib.create_material_expression(m,u.MaterialExpressionConstant);rough.r=.98;lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);ae.save_loaded_asset(m)
cs=(R/'Scripts/BuildL2PCGStreetfront.py').read_text(encoding='utf-8-sig');controls=[];exec(cs[cs.index('def curve'):cs.index('paths=[')])
verts=[];faces=[];uvs=[]
for name,cp,_,_ in d['road_paths']:
 pts=curve(cp);half=125 if 'Alley' in name else 225
 for side in [-1,1]:
  start=len(verts);length=0
  for i,p in enumerate(pts):
   a=pts[max(0,i-1)];b=pts[min(len(pts)-1,i+1)];dx=b[0]-a[0];dy=b[1]-a[1];ll=math.hypot(dx,dy);nx=-dy/ll*side;ny=dx/ll*side
   if i:length+=math.dist(p,pts[i-1])
   for j,offset in enumerate([half-65,half+180]):verts.append((p[0]+nx*offset,p[1]+ny*offset,-31));uvs.append((j,length/500))
   if i:
    k=start+(i-1)*2+1;faces.extend([(k,k+2,k+1),(k+1,k+2,k+3)])
mesh=imp('SM_RoadEdgeRibbons',verts,faces,uvs);add('RoadEdgeBlend',mesh.get_path_name(),(mesh.get_bounds().origin.x,mesh.get_bounds().origin.y,-31),(mesh.get_bounds().box_extent.x*2,mesh.get_bounds().box_extent.y*2,max(.01,mesh.get_bounds().box_extent.z*2)),0,m)
state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for c in caps.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=capcount and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert count==capcount,(count,capcount);assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(gable_instances=count,near_houses=len(near),detail_actors=len(created),pharmacy_enriched=True,road_edge_material=mp,gameplay_collision_unchanged=True),indent=2));u.log('L2_DETAIL_PASS_OK caps='+str(count)+' details='+str(len(created)))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)

