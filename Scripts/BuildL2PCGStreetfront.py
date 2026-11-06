"""Street-front PCG authoring: curved road ribbons and tightly grouped first-row buildings."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_street_spacing.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
original=list(sub.get_all_level_actors());source=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(source[source.index('def rect'):source.index('rng=random.Random')])
olddata=json.loads((out/'sampling.json').read_text());baseline=out/'before-streetfront-sampling.json'
if not baseline.exists():baseline.write_text(json.dumps(olddata,indent=2))
olddata=json.loads(baseline.read_text());base='/Game/Art/L2/PCGBuildings';templates=[u.load_asset(base+'/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)];assert all(templates)
# Catmull-Rom control lines; four streets skirt the protected courtyard and join the outer network.
controls=[('North',[(-5400,2500),(-3500,2450),(-1700,2300),(200,2370),(2200,2750),(5600,3400)],1,7),('South',[(-5400,-2600),(-3400,-2400),(-1500,-2350),(600,-2550),(2800,-2850),(5600,-3500)],-1,7),('West',[(-2650,-4500),(-2660,-2600),(-2550,-900),(-2800,700),(-3000,2200),(-3600,4300)],1,5),('East',[(1900,-4500),(1700,-2600),(1600,-700),(1900,1000),(2650,2700),(3500,4300)],-1,5)]
def curve(cp):
 arr=[cp[0]]+cp+[cp[-1]];res=[]
 for i in range(1,len(arr)-2):
  p0,p1,p2,p3=arr[i-1:i+3]
  for k in range(24):
   t=k/24;res.append(tuple(.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t*t*t) for j in range(2)))
 res.append(cp[-1]);return res
controls += [('NorthAlley',[(-1500,2320),(-1420,3300),(-1200,4400)],1,0),('SouthAlley',[(200,-2510),(450,-3550),(600,-4500)],-1,0)]
paths=[(name,curve(cp),side,target) for name,cp,side,target in controls];roads=[];newroads=[]
for a in original:
 label=a.get_actor_label()
 if label in ['L2Town_Street'+str(i) for i in range(4)]+['L2Soft_Road'+str(i) for i in range(4)]:a.static_mesh_component.set_visibility(False)
 if a.actor_has_tag('L2StreetSkeleton'):sub.destroy_actor(a)
# Import narrow curved road meshes, sharing the world-space stone material.
for name,points,side,target in paths:
 verts=[];faces=[];halfwidth=125 if 'Alley' in name else 225
 for i,p in enumerate(points):
  aa=points[max(i-1,0)];bb=points[min(i+1,len(points)-1)];dx=bb[0]-aa[0];dy=bb[1]-aa[1];ll=math.hypot(dx,dy);nx=-dy/ll;ny=dx/ll
  for sign in [-1,1]:verts.append((p[0]+nx*halfwidth*sign,p[1]+ny*halfwidth*sign,-34))
  if i:
   a=(i-1)*2+1;faces.extend([(a,a+2,a+1),(a+1,a+2,a+3)]);roads.append([verts[a-1][:2],verts[a][:2],verts[a+2][:2],verts[a+1][:2]])
 file=out/('SM_Street_'+name+'.obj');file.write_text(chr(10).join(['o Street']+['v %.5f %.5f %.5f'%v for v in verts]+['vt %.5f %.5f'%(v[0]/320,v[1]/320) for v in verts]+['f '+' '.join(str(v)+'/'+str(v) for v in f) for f in faces]))
 task=u.AssetImportTask();task.filename=str(file);task.destination_path=base+'/Roads';task.destination_name='SM_Street_'+name;task.automated=True;task.save=True;task.replace_existing=True
 opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L2Street_'+name);a.set_folder_path('L2/EnvironmentExtension/StreetSkeleton');a.tags=[u.Name('L2StreetSkeleton')];a.static_mesh_component.set_static_mesh(u.load_asset(task.imported_object_paths[0]));a.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/Town/Materials/M_Town_StoneRoad'));a.static_mesh_component.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False);newroads.append(a)
# Keep the original four courtyard approaches visible: they lead from the play surface to the new streets.
for a in sub.get_all_level_actors():
 if a.get_actor_label() in ['L2Soft_Road'+str(i) for i in range(4)]:a.static_mesh_component.set_visibility(True)
 if a.get_actor_label() in ['L2Town_Street'+str(i) for i in range(4,7)]:
  p,e=a.get_actor_bounds(False);roads.append(rect([p.x-e.x,p.x+e.x,p.y-e.y,p.y+e.y]))
masks=olddata['masks'];rng=random.Random(20261106);placements=[];polys=[];buckets=[[] for _ in templates]
def proposal(mi,x,y,yaw,scale,role):
 b=templates[mi].get_bounds();o=b.origin;e=b.box_extent;co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));poly=[(x+scale*(xx*co-yy*si),y+scale*(xx*si+yy*co)) for xx,yy in [(o.x-e.x,o.y-e.y),(o.x+e.x,o.y-e.y),(o.x+e.x,o.y+e.y),(o.x-e.x,o.y+e.y)]]
 if any(overlap(poly,p,75) for p in roads) or any(overlap(poly,rect(m)) for m in masks) or any(overlap(poly,p,80) for p in polys):return False
 z=-40-(o.z-e.z)*scale;point=u.PCGPoint();point.transform=u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=u.Vector(scale,scale,scale));point.seed=20261106+len(placements)*97;point.density=1;buckets[mi].append(point);polys.append(poly);placements.append(dict(template=mi,x=x,y=y,z=z,yaw=yaw,scale=scale,footprint=poly,role=role));return True
counts={}
for name,pts,side,target in paths:
 distances=[0]
 for p,q in zip(pts,pts[1:]):distances.append(distances[-1]+math.dist(p,q))
 # Concentrate the first row beside the play area, rather than fill distant endpoints first.
 mid=min(range(len(pts)),key=lambda i:math.hypot(pts[i][0]+650,pts[i][1]));candidate=list(range(max(7,mid-45),min(len(pts)-7,mid+46)))
 count=0
 for i in candidate:
  if count>=target:break
  mi=rng.choice([0,1,1,4,5,5,2]);scale=rng.uniform(.80,.95);p=pts[i];q=pts[i+1];angle=math.atan2(q[1]-p[1],q[0]-p[0]);nx=-math.sin(angle)*side;ny=math.cos(angle)*side;b=templates[mi].get_bounds();offset=225+(b.box_extent.y+abs(b.origin.y))*scale+rng.uniform(95,155)
  x=p[0]+nx*offset;y=p[1]+ny*offset;yaw=math.degrees(angle)+(0 if side==1 else 180)+rng.uniform(-8,8)
  if proposal(mi,x,y,yaw,scale,'Front_'+name):count+=1
 counts[name]=count
front=len(placements);assert front>=12,counts
def facing(x,y):
 nearest=min((p for _,pts,_,_ in paths for p in pts),key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
 return math.degrees(math.atan2(nearest[1]-y,nearest[0]-x))+90+rng.uniform(-8,8)
# Preserve back-row positions where compatible; only conflicting points are moved.
kept=0
for p in sorted(olddata['placements'],key=lambda p:-math.hypot(p['x']+650,p['y'])):
 if len(placements)>=48:break
 if proposal(p['template'],p['x'],p['y'],facing(p['x'],p['y']),p['scale'],'RetainedBack'):kept+=1
for attempt in range(30000):
 if len(placements)>=48:break
 mi=rng.randrange(8);x=rng.uniform(-8800,7600);y=rng.uniform(-5100,5000)
 proposal(mi,x,y,facing(x,y),rng.uniform(.8,1.0),'BackInfill')
assert len(placements)==48,len(placements)
gpath=base+'/PCG_L2_ClusteredBuildings';g=ae.load_asset(gpath)
for n in list(g.nodes):g.remove_node(n)
for mi,points in enumerate(buckets):
 node,settings=g.add_node_of_type(u.PCGCreatePointsSettings);settings.points_to_create=points;settings.cull_points_outside_volume=False;node.node_title='Streetfront grouped points '+str(mi)
 spawner,ss=g.add_node_of_type(u.PCGStaticMeshSpawnerSettings);ss.set_editor_property('execute_on_gpu',False);ss.set_mesh_selector_type(u.PCGMeshSelectorWeighted);selector=ss.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False)
 entry=u.PCGMeshSelectorWeightedEntry();desc=entry.get_editor_property('descriptor');desc.set_editor_property('static_mesh',templates[mi]);body=desc.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);desc.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',desc);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);g.add_edge(node,'Out',spawner,'In')
ae.save_loaded_asset(g)
for a in list(sub.get_all_level_actors()):
 if a.actor_has_tag('L2PCGBuildings'):sub.destroy_actor(a)
v=sub.spawn_actor_from_class(u.PCGVolume,u.Vector());v.set_actor_label('PCG_L2_StreetfrontBuildings');v.tags=[u.Name('L2PCGBuildings')];v.set_folder_path('L2/EnvironmentExtension/PCGBuildings');pc=v.get_component_by_class(u.PCGComponent);pc.set_graph(g);pc.generate_local(True)
state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<15:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=48 and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert count==48,count
  for i,p in enumerate(polys):assert not any(overlap(p,q,80) for q in polys[:i])
  assert ls.save_current_level()
  (out/'streetfront-report.json').write_text(json.dumps(dict(instances=count,front_row=front,front_groups=counts,retained_back=kept,road_width_cm=450,alley_width_cm=250,minimum_building_gap_cm=80,road_edge_clearance_cm=75,front_angle_jitter_degrees=8,road_polygons=roads,gameplay_masks=masks,road_paths=controls,road_overlap=0,building_overlap=0,pcg_graph=gpath,seed=20261106,placements=placements),indent=2));u.log('L2_STREETFRONT_OK '+str(counts))
 except Exception:u.log_error(traceback.format_exc());(out/'streetfront-error.txt').write_text(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)




