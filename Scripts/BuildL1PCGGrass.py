import unreal,json,random,math,time,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();out=r/'SourceArt/L1/TGJ_L1_20261031/PCGGrass';out.mkdir(exist_ok=True);e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors())
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z]
protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode) or isinstance(a,unreal.PlayerStart)};formal=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(formal.read_bytes()).hexdigest()
# Replace the remaining spherical ridge silhouettes with faceted source rock meshes.
rocks=[]
for a in actors:
 label=a.get_actor_label()
 if not label.startswith(('Background_Ridge','LandscapePolish_FarRidge')):continue
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 if c.get_editor_property('static_mesh').get_path_name().startswith('/Game/Art/Quaternius'):continue
 o,ex=a.get_actor_bounds(False);mat=c.get_material(0);mesh=unreal.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_Rock_Medium_'+str(len(rocks)%3+1));b=mesh.get_bounds();scale=[ex.x/b.box_extent.x,ex.y/b.box_extent.y,ex.z/b.box_extent.z];c.set_static_mesh(mesh);c.set_material(0,mat);a.set_actor_scale3d(unreal.Vector(*scale));a.set_actor_location(unreal.Vector(o.x-b.origin.x*scale[0],o.y-b.origin.y*scale[1],o.z-b.origin.z*scale[2]),False,False);rocks.append(label)
# Exact sampling on known flat bank surfaces, with conservative gameplay exclusion masks.
exclusions=[(1150,-800,550,800)]
for a in actors:
 if isinstance(a,unreal.WMNode):
  v=a.get_actor_location();exclusions.append((v.x,v.y,230,230))
 elif a.actor_has_tag('GameplayCollisionProxy') and a.get_actor_label() not in ['EastBank','WestBank','Boundary']:
  o,ex=a.get_actor_bounds(False);exclusions.append((o.x,o.y,ex.x+100,ex.y+100))
route=[[(2350,1700),(2350,1350),(1800,1000),(1100,600),(1700,-150),(1650,-1150)],[(-1100,600),(-1450,-450),(-2150,-1450),(-2350,-1800)]]
def segment_dist(x,y,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
random.seed(782);points=[];coords=[]
for side in [-1,1]:
 for ix in range(35):
  for iy in range(57):
   x=side*(470+ix*68+random.uniform(-20,20));y=-1950+iy*68+random.uniform(-20,20)
   if any(abs(x-cx)<ex and abs(y-cy)<ey for cx,cy,ex,ey in exclusions):continue
   if any(segment_dist(x,y,a,b)<160 for path in route for a,b in zip(path,path[1:])):continue
   if random.random()<.12:continue
   k=random.uniform(.18,.30);p=unreal.PCGPoint();p.transform=unreal.Transform(location=unreal.Vector(x,y,1),rotation=unreal.Rotator(yaw=random.uniform(-180,180)),scale=unreal.Vector(k,k,k));p.seed=len(points)+17;p.density=1;points.append(p);coords.append([x,y,1])
path='/Game/Art/L1/PCG/PCG_L1_Grass_FromTemplate'
if ae.does_asset_exist(path):g=ae.load_asset(path)
else:g=ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',path)
spawner=next(n for n in g.nodes if isinstance(n.get_settings(),unreal.PCGStaticMeshSpawnerSettings))
for n in list(g.nodes):
 if n!=spawner:g.remove_node(n)
g.set_editor_property('is_template',False);g.set_editor_property('use_hierarchical_generation',False)
node,settings=g.add_node_of_type(unreal.PCGCreatePointsSettings);settings.set_editor_property('points_to_create',points);settings.set_editor_property('cull_points_outside_volume',False);node.set_editor_property('node_title','Bank grass points - gameplay masks')
ss=spawner.get_settings();ss.set_editor_property('execute_on_gpu',False);ss.set_mesh_selector_type(unreal.PCGMeshSelectorWeighted);selector=ss.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False);entries=[]
for name,weight in [('Grass_Common_Short',7),('Grass_Common_Tall',2),('Clover_2',1)]:
 entry=unreal.PCGMeshSelectorWeightedEntry();desc=entry.get_editor_property('descriptor');desc.set_editor_property('static_mesh',unreal.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+name));mesh=unreal.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+name);desc.set_editor_property('override_materials',[mesh.get_material(i) for i in range(len(mesh.static_materials))]);desc.set_editor_property('instance_start_cull_distance',5000);desc.set_editor_property('instance_end_cull_distance',8000);body=desc.get_editor_property('body_instance');body.set_editor_property('collision_enabled',unreal.CollisionEnabled.NO_COLLISION);desc.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',desc);entry.set_editor_property('weight',weight);entries.append(entry)
selector.set_editor_property('mesh_entries',entries);g.add_edge(node,'Out',spawner,'In');ae.save_loaded_asset(g)
for matname in ['Grass','Leaves']:
 m=ae.load_asset('/Game/Art/Quaternius/Nature/Materials/M_'+matname);unreal.MaterialEditingLibrary.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);unreal.MaterialEditingLibrary.recompile_material(m);ae.save_loaded_asset(m)
volume=next((a for a in actors if a.get_actor_label()=='PCG_L1_BankGrass'),None)
if not volume:volume=s.spawn_actor_from_class(unreal.PCGVolume,unreal.Vector())
volume.set_actor_label('PCG_L1_BankGrass');volume.set_folder_path('L1_ArtTest/15_PCGGrass');pc=volume.get_component_by_class(unreal.PCGComponent);pc.set_graph(g);pc.generate_local(True)
(out/'sampling.json').write_text(json.dumps(dict(point_count=len(points),route_clearance_cm=160,interaction_clearance_cm=230,seed=782,coordinates=coords),indent=2),encoding='utf-8')
st={'start':time.monotonic(),'done':False}
def tick(dt):
 if st['done'] or time.monotonic()-st['start']<25:return
 st['done']=True
 components=[]
 for a in s.get_all_level_actors():
  for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
   if c.get_instance_count()>0:components.append(c)
 count=sum(c.get_instance_count() for c in components)
 assert count==len(points),(count,len(points))
 for c in components:c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
 assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected);assert e.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==h
 (out/'report.json').write_text(json.dumps(dict(template='/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',adaptation='CPU point sampling for static mesh banks, weighted mesh spawner retained',graph=path,grass_instances=count,instance_components=len(components),ridge_meshes_replaced=len(rocks),protected_actors=len(protected),formal_unchanged=True),indent=2),encoding='utf-8');unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(tick)
