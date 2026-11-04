"""PCG architectural trim, asset staircases and randomized planting beside stairs."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/StepDetail';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_stair_asset_detail.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
d=json.loads((R/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text());layout=json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text());data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text());base='/Game/Art/L2/Detail';src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')]);ss=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(ss[ss.index('def rect'):ss.index('rng=random.Random')]);exec((R/'Scripts/L2InteriorMasks.py').read_text(encoding='utf-8-sig'));interiors=house_interiors(d,layout)
near=[]
for side in [-1,1]:near.extend(sorted([p for p in d['placements'] if p['y']*side>2000],key=lambda p:(p['x']+650)**2+p['y']**2)[:4])
stair_masks=[]
rng=random.Random(20261118);roadpolys=d['road_polygons'];buckets={};records=[];step_houses=[];actors=list(sub.get_all_level_actors())
for a in actors:
 if a.actor_has_tag('L2Priority23') and a.get_actor_label().startswith('L2P23_Doorstep'):sub.destroy_actor(a)
stone=ae.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');lib.set_material_usage(stone,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(stone,only_if_is_dirty=False)
wood=ae.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood');lib.set_material_usage(wood,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(wood,only_if_is_dirty=False)
def asset(key):return u.load_asset(data[key]['path'] if key in data else key)
def point(kind,key,center,size,yaw,mat=None,plant=False):
 sx,sy,sz=size;a=math.radians(yaw);co=math.cos(a);si=math.sin(a);x,y,z=center;poly=[(x+xx*co-yy*si,y+xx*si+yy*co) for xx,yy in [(-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)]]
 if any(overlap(poly,r,8) for r in roadpolys):return False
 if plant and any(overlap(poly,room,5) for room in interiors):return False
 mesh=asset(key);b=mesh.get_bounds();scale=u.Vector(sx/max(b.box_extent.x*2,.01),sy/max(b.box_extent.y*2,.01),sz/max(b.box_extent.z*2,.01));ox=b.origin.x*scale.x;oy=b.origin.y*scale.y;pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(x-ox*co+oy*si,y-ox*si-oy*co,z-b.origin.z*scale.z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=scale);pt.seed=20261118+len(records);pt.density=1
 bucket=buckets.setdefault(kind,dict(mesh=mesh,mat=mat,points=[]));bucket['points'].append(pt);records.append(dict(kind=kind,footprint=poly,plant=plant));return True
cube='/Engine/BasicShapes/Cube';grass=ae.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Grass');gray=ae.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Grass_GrayGreen');rocks=ae.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_PathRocks');leaf=ae.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Leaves')
# Closed stone step asset, retaining the same dimensions and PCG points.
verts=[];faces=[]
for j in range(5):
 x0,x1=-85,85;y0=-97.5+j*39;y1=y0+39;z0=0;z1=(j+1)*20;k=len(verts)+1
 verts.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
 faces.extend([tuple(k+i for i in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
obj=out/'SM_ClosedStoneStair.obj';obj.write_text(chr(10).join(['o StoneStair']+['v %.4f %.4f %.4f'%v for v in verts]+['vt %.4f %.4f'%(v[0]/200,v[2]/200) for v in verts]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces]))
task=u.AssetImportTask();task.filename=str(obj);task.destination_path=base+'/Meshes';task.destination_name='SM_ClosedStoneStair';task.automated=True;task.save=True;task.replace_existing=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths;stair_mesh_path=task.imported_object_paths[0]
for hi,p in enumerate(near):
 mi=p['template'];w,dep=layout[mi][4:6]
 if mi%4==3:w=min(w,620);dep=min(dep,700)
 xy=p['scale'];sz=p['scale_z'];yaw=p['yaw'];co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));floor=-40+p.get('terrace_rise_cm',0);h=[1080,900,1390,1580,1150,970,1250,1650][mi];levels=4 if mi%4==3 else 3 if mi%4 in [0,2] else 2
 def pos(x,y,z):return (p['x']+x*co-y*si,p['y']+x*si+y*co,z)
 # Stone door surround and window lintels, with a clear central opening.
 yy=-dep*xy/2-20;dh=220*sz
 for side in [-1,1]:point('StoneDoorJamb',cube,pos(side*(65*xy+10),yy,floor+dh/2),(22,28,dh+20),yaw,stone)
 point('StoneDoorLintel',cube,pos(0,yy,floor+dh+14),(150*xy+35,32,26),yaw,stone)
 windowz=p['z']+(340+(h-340)*.5/(levels-1))*sz
 for side in [-1,1]:
  point('WindowLintel',cube,pos(side*w*xy*.24,yy,windowz+80*sz),(135*xy,36,20),yaw,stone)
  point('TimberSupport','Prop_Support',pos(side*w*xy*.32,yy-35,windowz-120*sz),(38,90,95),yaw)
 if hi%3==1:point('WallVine','Prop_Vine1',pos(-w*xy*.4,yy-22,floor+h*sz*.55),(100,25,min(360,h*sz*.6)),yaw)
 rise=p.get('terrace_rise_cm',0)
 if rise:
  sy=195;center=pos(0,-dep*xy/2-105,-40+rise/2)
  if point('AssetStoneStair',stair_mesh_path,center,(170,sy,rise),yaw+180,stone):step_houses.append(hi)
  stair_masks.append([pos(xx,-dep*xy/2+yy,0)[:2] for xx,yy in [(-60,-20),(60,-20),(60,-370),(-60,-370)]])
  for side in [-1,1]:
   point('StairCheek',cube,pos(side*102,-dep*xy/2-105,-40+(rise+12)/2),(26,210,rise+12),yaw,stone)
   for j in range(16):
    xx=side*rng.uniform(145,250);yy=-dep*xy/2-rng.uniform(10,280);kind=rng.choice(['StepGrass','StepGrass','StepFern','StepPebble']);zz=-37
    if kind=='StepGrass':sx=rng.uniform(40,75);point(kind,'/Game/Art/Quaternius/Nature/Meshes/SM_Grass_Common_Short',pos(xx,yy,zz+20),(sx,sx*.8,rng.uniform(25,45)),rng.uniform(-180,180),gray if j%3==0 else grass,True)
    elif kind=='StepFern':point(kind,'/Game/Art/Quaternius/Nature/Meshes/SM_Fern_1',pos(xx,yy,zz+20),(55,55,40),rng.uniform(-180,180),leaf,True)
    else:point(kind,'/Game/Art/Quaternius/Nature/Meshes/SM_Pebble_Round_1',pos(xx,yy,zz+7),(30,24,14),rng.uniform(-180,180),rocks,False)
branches=[]
for kind,item in buckets.items():
 mesh=item['mesh'];mat=item['mat'];mats=[]
 if mat:
  if isinstance(mat,u.MaterialInstanceConstant):lib.set_material_usage(mat.parent,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(mat.parent,only_if_is_dirty=False)
  else:lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
  ae.save_loaded_asset(mat,only_if_is_dirty=False);mats=[mat]*len(mesh.static_materials)
 else:
  for i in range(len(mesh.static_materials)):
   m=mesh.get_material(i);lib.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(m,only_if_is_dirty=False);mats.append(m)
 branches.append((mesh,item['points'],mats))
# Remove pre-existing plants from the stair and approach center, preserving side planting.
plant_volumes=[]
for tag,gp in [('L2PCGRoadVerges','/Game/Art/L2/PCGBuildings/PCG_L2_RoadVerges'),('L2PCGStreetEdges','/Game/Art/L2/PCGBuildings/PCG_L2_FacadeEdges')]:
 g=ae.load_asset(gp);settings=[n.get_settings() for n in g.nodes];pn=[n for n in settings if isinstance(n,u.PCGCreatePointsSettings)];sn=[n for n in settings if isinstance(n,u.PCGStaticMeshSpawnerSettings)];total=0
 for pnode,snode in zip(pn,sn):
  mesh=snode.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries')[0].get_editor_property('descriptor').get_editor_property('static_mesh');kept=[]
  for pt in pnode.points_to_create:
   t=pt.transform;mb=mesh.get_bounds();aa=math.radians(t.rotation.rotator().yaw);cc=math.cos(aa);ss=math.sin(aa);poly=[(t.translation.x+x*t.scale3d.x*cc-y*t.scale3d.y*ss,t.translation.y+x*t.scale3d.x*ss+y*t.scale3d.y*cc) for x,y in [(mb.origin.x-mb.box_extent.x,mb.origin.y-mb.box_extent.y),(mb.origin.x+mb.box_extent.x,mb.origin.y-mb.box_extent.y),(mb.origin.x+mb.box_extent.x,mb.origin.y+mb.box_extent.y),(mb.origin.x-mb.box_extent.x,mb.origin.y+mb.box_extent.y)]]
   if any(k in mesh.get_name() for k in ['Grass','Clover','Flower','Fern','Bush','Plant']) and any(overlap(poly,m) for m in stair_masks):continue
   kept.append(pt)
  pnode.set_editor_property('points_to_create',kept);total+=len(kept)
 ae.save_loaded_asset(g,only_if_is_dirty=False);pv=next(a for a in sub.get_all_level_actors() if a.actor_has_tag(tag));pc=pv.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);plant_volumes.append((pv,pc,total))
v=volume('PCG_L2_StairAndFacadeDetail','L2PCGStairDetail',graph(base+'/PCG_L2_StairAndFacadeDetail',branches));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<18:return
 if not state.get('plants_generated'):
  for pv,pc,total in plant_volumes:pc.generate_local(True)
  state['plants_generated']=True;state['at']=time.monotonic();return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records));assert len(step_houses)==3,step_houses
  for rec in records:
   assert not any(overlap(rec['footprint'],r,8) for r in roadpolys)
   if rec['plant']:assert not any(overlap(rec['footprint'],room,5) for room in interiors)
  assert all(sum(c.get_instance_count() for c in pv.get_components_by_class(u.InstancedStaticMeshComponent))==total for pv,pc,total in plant_volumes)
  road_v,_,road_total=plant_volumes[0];rp=R/'SourceArt/L2/PCGBuildings/road-verges-report.json';rd=json.loads(rp.read_text());rd['instances']=road_total;rd['stair_centers_excluded']=True;rp.write_text(json.dumps(rd,indent=2))
  assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(near_houses=len(near),stair_houses=len(step_houses),asset_counts={k:len(x['points']) for k,x in buckets.items()},instances=count,road_clear=True,indoor_plants=0,collision=False),indent=2));u.log('L2_STAIR_FACADE_DETAIL_OK '+str({k:len(x['points']) for k,x in buckets.items()}))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)

