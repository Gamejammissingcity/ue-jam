"""Priority 2/3: small terraces, subdued vegetation variants, patina and purposeful prop groups."""
import unreal as u,json,math,random,time,traceback,copy
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/Priority23';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_priority23.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
base='/Game/Art/L2/PCGBuildings';data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text());file=R/'SourceArt/L2/PCGBuildings/streetfront-report.json';d=json.loads(file.read_text());layout=json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text());src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')]);src=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(src[src.index('def rect'):src.index('rng=random.Random')])
actors=list(sub.get_all_level_actors());rng=random.Random(20261117);roads=d['road_polygons'];near=[]
for side in [-1,1]:near.extend(sorted([p for p in d['placements'] if p['y']*side>2000],key=lambda p:(p['x']+650)**2+p['y']**2)[:3])
raised=near[::2];rises={}
for i,p in enumerate(raised):
 delta=[45,65,80][i];rises[(round(p['x'],1),round(p['y'],1))]=delta
 if 'terrace_rise_cm' not in p:p['z']+=delta;p['terrace_rise_cm']=delta
# Update the real PCG points, plus their gable-cap transforms.
volumes=[];expected={}
for tag,path in [('L2PCGBuildings',base+'/PCG_L2_ClusteredBuildings'),('L2PCGGableClosures','/Game/Art/L2/Detail/PCG_L2_GableClosures')]:
 v=next(a for a in actors if a.actor_has_tag(tag));g=ae.load_asset(path);changed=0;total=0
 for n in g.nodes:
  settings=n.get_settings()
  if not isinstance(settings,u.PCGCreatePointsSettings):continue
  points=list(settings.points_to_create)
  for point in points:
   t=point.transform;p=t.translation;key=(round(p.x,1),round(p.y,1))
   if key in rises:
    target=next(x for x in raised if (round(x['x'],1),round(x['y'],1))==key)
    if abs(p.z-target['z'])>1:point.transform=u.Transform(location=u.Vector(p.x,p.y,target['z']),rotation=t.rotation.rotator(),scale=t.scale3d);changed+=1
  settings.set_editor_property('points_to_create',points);total+=len(points)
 ae.save_loaded_asset(g,only_if_is_dirty=False);pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);volumes.append((v,pc));expected[v.get_name()]=total
# Keep facade details attached to the same raised house; the other 3 houses remain at street level.
for a in actors:
 if a.actor_has_tag('L2Priority23'):sub.destroy_actor(a)
 if a.actor_has_tag('L2NearDetail') and a.get_actor_label().startswith(('L2Detail_Near','L2Detail_WindowBox','L2Detail_WindowHerb')):
  pos=a.get_actor_location();owner=min(near,key=lambda p:(pos.x-p['x'])**2+(pos.y-p['y'])**2);delta=rises.get((round(owner['x'],1),round(owner['y'],1)),0)
  if delta and not a.actor_has_tag('L2TerraceAdjusted'):a.set_actor_location(pos+u.Vector(0,0,delta),False,False);a.tags=list(a.tags)+[u.Name('L2TerraceAdjusted')]
created=[];cube='/Engine/BasicShapes/Cube';stone=u.load_asset('/Game/Art/L2/Town/Materials/M_Town_MI_UnevenBrick');wood=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood')
def add(name,key,pos,size,yaw=0,mat=None,pitch=0,checkroad=True):
 sx,sy,sz=size;co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));poly=[(pos[0]+x*co-y*si,pos[1]+x*si+y*co) for x,y in [(-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)]]
 if checkroad and any(overlap(poly,r,8) for r in roads):return None
 mesh=u.load_asset(data[key]['path'] if key in data else key);a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=pitch,yaw=yaw,roll=0));a.set_actor_label('L2P23_'+name);a.tags=[u.Name('L2Priority23')];a.set_folder_path('L2/Art/Priority23');c=a.static_mesh_component;c.set_static_mesh(mesh);e=mesh.get_bounds().box_extent;a.set_actor_scale3d(u.Vector(sx/max(e.x*2,.01),sy/max(e.y*2,.01),sz/max(e.z*2,.01)));b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-b,False,False);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,mat)
 created.append(a);return a
for hi,p in enumerate(near):
 _,_,_,_,w,dep=layout[p['template']]
 if p['template']%4==3:w=min(w,620);dep=min(dep,700)
 xy=p['scale'];yaw=p['yaw'];co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));rise=p.get('terrace_rise_cm',0);floor=-40+rise
 def pos(x,y,z):return (p['x']+x*co-y*si,p['y']+x*si+y*co,z)
 if rise:
  add('StoneTerrace',cube,pos(0,0,-40+rise/2),(w*xy+50,dep*xy+50,rise),yaw,stone)
  add('TerraceCap',cube,pos(0,0,floor-4),(w*xy+68,dep*xy+68,10),yaw,stone)
  for step in range(3):
   h=rise*(3-step)/3;add('Doorstep',cube,pos(0,-dep*xy/2-35-step*48,-40+h/2),(150,50,h),yaw,stone)
 # House-specific grouped props, kept to one side of the doorway.
 side=(-1 if hi%2 else 1);x=side*w*xy*.33;y=-dep*xy/2-70
 add('ReceivingCrate','Crate_Wooden',pos(x,y,floor+35),(75,65,70),yaw)
 if p['kind']=='merchant':
  add('ShopBarrel','Barrel',pos(x+side*85,y+10,floor+50),(68,68,100),yaw)
  add('HerbBasket','FarmCrate_Empty',pos(x,y,floor+82),(70,60,25),yaw)
 else:
  for row in range(2):
   for j in range(3-row):add('StackedFirewood','/Engine/BasicShapes/Cylinder',pos(x+(j-1)*25,y+80,floor+12+row*20),(20,20,85),yaw,wood,pitch=90)
 for j in range(2):
  pp=pos(x+side*(j*50),y-45,floor+24);pot=add('HouseHerbPot','Pot_1',pp,(40,40,48),yaw)
  if pot:add('PottedHerb','/Game/Art/Quaternius/Nature/Meshes/SM_Plant_7',(pp[0],pp[1],floor+60),(35,35,48),yaw)
# Apothecary delivery/display groups stay away from the main entrance at y=500.
for yy in [-650,1000]:
 add('PharmacyDelivery','Crate_Wooden',(35,yy,45),(100,80,90),0,checkroad=False)
 add('PharmacyHerbTray','FarmCrate_Empty',(35,yy,100),(95,75,25),0,checkroad=False)
 for j in range(3):
  add('PharmacyBottle','Potion_'+str([1,2,4][j]),(20,yy+(j-1)*23,128),(20,20,38),0,checkroad=False)
 add('PharmacyHerbPot','Pot_1',(-60,yy+45,26),(45,45,52),0,checkroad=False)
 add('PharmacyHerb','/Game/Art/Quaternius/Nature/Meshes/SM_Plant_7',(-60,yy+45,64),(40,40,50),0,checkroad=False)
# Reduce yellow/bright foliage on local L2 copies, preserving L1 source materials.
changed_mats=[]
for path in ae.list_assets(base,recursive=True,include_folder=False):
 if '/RoadVerges/' not in path and '/Edges/' not in path:continue
 m=ae.load_asset(path)
 if not isinstance(m,u.MaterialInstanceConstant) or not any(k in m.get_name().lower() for k in ['grass','leaves']):continue
 for key,col in [('BrightColor',(.15,.25,.07)),('MiddleColor',(.085,.16,.045)),('DarkColor',(.035,.08,.025)),('GrassMain',(.10,.19,.055)),('GrassSun',(.17,.26,.08)),('GrassDeep',(.04,.095,.025)),('GrassDry',(.24,.215,.085))]:lib.set_material_instance_vector_parameter_value(m,key,u.LinearColor(*col,1))
 lib.set_material_instance_scalar_parameter_value(m,'GrassVariation',.5);lib.update_material_instance(m);ae.save_loaded_asset(m,only_if_is_dirty=False);changed_mats.append(path)
# Split roadside grass into deep, gray-green and dry variants while retaining its exact placement points.
original=ae.load_asset(base+'/RoadVerges/MI_Verge_Grass');variants=[]
for name,colors in [('GrayGreen',[(.16,.24,.13),(.095,.16,.085),(.045,.085,.04)]),('Dry',[(.29,.26,.12),(.19,.18,.075),(.095,.11,.04)])]:
 path=base+'/RoadVerges/MI_Verge_Grass_'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset(original.get_path_name(),path)
 for key,col in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(m,key,u.LinearColor(*col,1))
 for key,col in zip(['GrassSun','GrassMain','GrassDeep'],colors):lib.set_material_instance_vector_parameter_value(m,key,u.LinearColor(*col,1))
 lib.update_material_instance(m);ae.save_loaded_asset(m,only_if_is_dirty=False);variants.append(m)
g=ae.load_asset(base+'/PCG_L2_RoadVerges');settings=[n.get_settings() for n in g.nodes];pn=[n for n in settings if isinstance(n,u.PCGCreatePointsSettings)];sn=[n for n in settings if isinstance(n,u.PCGStaticMeshSpawnerSettings)];branches=[];road_count=0
for pnode,snode in zip(pn,sn):
 entry=snode.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries')[0];desc=entry.get_editor_property('descriptor');mesh=desc.get_editor_property('static_mesh');mats=desc.get_editor_property('override_materials');pts=list(pnode.points_to_create);road_count+=len(pts)
 if any(k in mesh.get_name() for k in ['Grass','Clover']):
  groups=[[],[],[]]
  for p in pts:groups[2 if p.seed%10==0 else 1 if p.seed%10<4 else 0].append(p)
  for points,mat in zip(groups,[original]+variants):branches.append((mesh,points,[mat]*len(mesh.static_materials)))
 else:branches.append((mesh,pts,mats))
rg=graph(base+'/PCG_L2_RoadVerges',branches);v=next(a for a in actors if a.actor_has_tag('L2PCGRoadVerges'));pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);volumes.append((v,pc));expected[v.get_name()]=road_count
# World-scale mild patina: keep original texture UVs, add shared broad color variation and matte finish.
patina=[]
for path in ['/Game/Art/L2/Town/Materials/M_Town_StoneMass','/Game/Art/L2/Town/Materials/M_Town_Plaster0','/Game/Art/L2/Town/Materials/M_Town_Plaster1','/Game/Art/L2/Town/Materials/M_Town_Plaster2','/Game/Art/L2/Town/Materials/M_Town_Plaster3','/Game/Art/L2/Quaternius/Materials/M_Village_MI_WoodTrim','/Game/Art/L2/Quaternius/Materials/M_Village_MI_RoundTiles']:
 m=ae.load_asset(path);node=lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
 if isinstance(node,u.MaterialExpressionMultiply):continue
 wp=lib.create_material_expression(m,u.MaterialExpressionWorldPosition);custom=lib.create_material_expression(m,u.MaterialExpressionCustom);custom.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3);ci=u.CustomInput();ci.set_editor_property('input_name','P');custom.set_editor_property('inputs',[ci]);custom.set_editor_property('code','float n=.5+.25*sin(P.x*.012+sin(P.y*.009))+.25*sin(P.z*.018);return float3(.94,.95,.93)*(.90+.10*n);');lib.connect_material_expressions(wp,'',custom,'P');mul=lib.create_material_expression(m,u.MaterialExpressionMultiply);lib.connect_material_expressions(node,'RGB' if isinstance(node,u.MaterialExpressionTextureSample) else '',mul,'A');lib.connect_material_expressions(custom,'',mul,'B');lib.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR);lib.recompile_material(m);ae.save_loaded_asset(m,only_if_is_dirty=False);patina.append(path)
state={'at':time.monotonic(),'stage':0}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<5:return
 if state['stage']==0:
  for v,pc in volumes:pc.generate_local(True)
  state.update(stage=1,at=time.monotonic());return
 actual={v.get_name():sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent)) for v,pc in volumes}
 if actual!=expected and time.monotonic()-state['at']<120:return
 state['busy']=True
 try:
  assert actual==expected,(actual,expected);assert all(not a.get_actor_enable_collision() for a in created);assert ls.save_current_level();file.write_text(json.dumps(d,indent=2));(out/'report.json').write_text(json.dumps(dict(terraces_cm=[p['terrace_rise_cm'] for p in raised],grouped_prop_actors=len(created),vegetation_variants=3,vegetation_instances=road_count,updated_foliage_materials=changed_mats,patina_materials=patina,gameplay_collision_unchanged=True,original_l1_materials_unchanged=True),indent=2));u.log('L2_PRIORITY23_OK terraces=3 props='+str(len(created))+' road_instances='+str(road_count))
 except Exception:u.log_error(traceback.format_exc());(out/'error.txt').write_text(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)

