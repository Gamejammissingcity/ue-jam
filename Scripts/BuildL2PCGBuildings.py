"""Seeded clustered PCG building distribution with footprint-level street masks."""
import unreal as u,json,math,random,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
backup=R/'Artifacts/L2_before_PCG_buildings.umap'
if not backup.exists():backup.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors());old=[a for a in actors if a.actor_has_tag('L2DenseBuildings')]
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return ([round(v,3) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]],a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)])
protected={a.get_name():sig(a) for a in actors if a not in old and not a.actor_has_tag('L2PCGBuildings')}
base='/Game/Art/L2/PCGBuildings';templates=[];layout=json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text(encoding='utf-8-sig'))
# Merge whole buildings with original material slots retained, never bake shared textures.
for hi in range(8):
 path=base+'/Meshes/SM_L2_Building%02d'%hi
 if ae.does_asset_exist(base+'/Meshes/SM_SM_L2_Building%02d'%hi):path=base+'/Meshes/SM_SM_L2_Building%02d'%hi
 if not ae.does_asset_exist(path):
  parts=[a for a in old if a.get_actor_label().startswith('L2Dense_%02d_'%hi)];assert parts,hi
  _,cx,cy,yaw,_,_=layout[hi];ang=math.radians(-yaw);co=math.cos(ang);si=math.sin(ang)
  saved=[(a,a.get_actor_transform()) for a in parts]
  for a,t in saved:
   p=a.get_actor_location();dx=p.x-cx;dy=p.y-cy;q=a.get_actor_rotation()
   a.set_actor_location(u.Vector(dx*co-dy*si,dx*si+dy*co,p.z+40),False,False);a.set_actor_rotation(u.Rotator(pitch=q.pitch,yaw=q.yaw-yaw,roll=q.roll),False)
  opt=u.EditorScriptingMergeStaticMeshActorsOptions();opt.base_package_name=path;opt.new_actor_label='PCGBuildingTemplate';opt.destroy_source_actors=False;opt.spawn_merged_actor=True
  settings=opt.mesh_merging_settings;settings.set_editor_property('pivot_type',u.MeshMergePivotType.WORLD_ORIGIN);settings.set_editor_property('merge_materials',False);settings.set_editor_property('merge_physics_data',False);opt.mesh_merging_settings=settings
  merged=u.get_editor_subsystem(u.StaticMeshEditorSubsystem).merge_static_mesh_actors(parts,opt);assert merged,'merge failed'
  mesh=merged.static_mesh_component.static_mesh;path=mesh.get_path_name().split('.')[0];ae.save_loaded_asset(mesh);sub.destroy_actor(merged)
  for a,t in saved:a.set_actor_transform(t,False,False)
  u.log('L2_PCG_TEMPLATE_READY '+path)
 mesh=u.load_asset(path);assert mesh,path;templates.append(mesh)
# Save instanced-rendering support before PCG generation; editor auto-fixes alone are not persistent.
for material in {mesh.get_material(i) for mesh in templates for i in range(len(mesh.static_materials)) if mesh.get_material(i)}:
 u.MaterialEditingLibrary.set_material_usage(material,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
 assert material.get_editor_property('used_with_instanced_static_meshes')
 assert ae.save_loaded_asset(material,only_if_is_dirty=False)
# Conservative road rectangles include the existing curved approach bounds.
roads=[];masks=[(-2320,1020,-2120,2120,'Playable courtyard/pharmacy')]
for a in actors:
 label=a.get_actor_label()
 if (label.startswith('L2Town_Street') and label[len('L2Town_Street'):].isdigit()) or (label.startswith('L2Soft_Road') and label[len('L2Soft_Road'):].isdigit()):
  p,e=a.get_actor_bounds(False);roads.append((p.x-e.x-100,p.x+e.x+100,p.y-e.y-100,p.y+e.y+100,label))
 if label.startswith('L2Town_House') and label.endswith('_Base'):
  p,e=a.get_actor_bounds(False);masks.append((p.x-e.x-120,p.x+e.x+120,p.y-e.y-120,p.y+e.y+120,label))
 if isinstance(a,(u.WMNode,u.WML2CloudPiece)):
  p,e=a.get_actor_bounds(False)
  if p.z-e.z<1900 and max(e.x,e.y)<2000:masks.append((p.x-max(e.x,120)-180,p.x+max(e.x,120)+180,p.y-max(e.y,120)-180,p.y+max(e.y,120)+180,label))
assert len(roads)>=11,len(roads)
def rect(r):return [(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])]
def overlap(a,b,gap=0):
 for poly in [a,b]:
  for i in range(len(poly)):
   p=poly[i];q=poly[(i+1)%len(poly)];dx=q[0]-p[0];dy=q[1]-p[1];length=math.hypot(dx,dy)
   if length<.001:continue
   nx=-dy/length;ny=dx/length;aa=[x*nx+y*ny for x,y in a];bb=[x*nx+y*ny for x,y in b]
   if max(aa)+gap<min(bb) or max(bb)+gap<min(aa):return False
 return True
rng=random.Random(20261104);placements=[];polys=[];buckets=[[] for _ in templates];centers=[]
while len(centers)<24:
 x=rng.uniform(-8500,7200);y=rng.uniform(-4900,5300)
 if any(r[0]-250<x<r[1]+250 and r[2]-250<y<r[3]+250 for r in masks+roads):continue
 centers.append((x,y,rng.uniform(450,1100)))
for attempt in range(100000):
 if len(placements)>=48:break
 cluster=centers[rng.randrange(len(centers))];x=rng.gauss(cluster[0],cluster[2]);y=rng.gauss(cluster[1],cluster[2])
 if not (-9000<x<7800 and -5200<y<4800):continue
 mi=rng.randrange(8);mesh=templates[mi];scale=rng.uniform(.82,1.04)
 nearest=min(roads,key=lambda r:max(r[0]-x,0,x-r[1])**2+max(r[2]-y,0,y-r[3])**2)
 tx=max(nearest[0],min(x,nearest[1]));ty=max(nearest[2],min(y,nearest[3]));yaw=math.degrees(math.atan2(ty-y,tx-x))+90+rng.uniform(-22,22)
 ang=math.radians(yaw);co=math.cos(ang);si=math.sin(ang);b=mesh.get_bounds();o=b.origin;e=b.box_extent
 poly=[]
 for dx,dy in [(o.x-e.x,o.y-e.y),(o.x+e.x,o.y-e.y),(o.x+e.x,o.y+e.y),(o.x-e.x,o.y+e.y)]:poly.append((x+scale*(dx*co-dy*si),y+scale*(dx*si+dy*co)))
 if any(overlap(poly,rect(r)) for r in roads+masks):continue
 gap=rng.uniform(45,220)
 if any(overlap(poly,p,gap) for p in polys):continue
 z=-40-(o.z-e.z)*scale
 point=u.PCGPoint();point.transform=u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=u.Vector(scale,scale,scale));point.seed=20261104+len(placements)*97;point.density=1;buckets[mi].append(point)
 placements.append(dict(template=mi,x=x,y=y,z=z,yaw=yaw,scale=scale,footprint=poly));polys.append(poly)
assert len(placements)==48,len(placements)
# True PCG graph output: eight create-points branches feed whole-building instanced mesh spawners.
gpath=base+'/PCG_L2_ClusteredBuildings'
g=ae.load_asset(gpath) if ae.does_asset_exist(gpath) else ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',gpath)
for n in list(g.nodes):g.remove_node(n)
g.set_editor_property('is_template',False);g.set_editor_property('use_hierarchical_generation',False)
for mi,points in enumerate(buckets):
 node,settings=g.add_node_of_type(u.PCGCreatePointsSettings);settings.points_to_create=points;settings.cull_points_outside_volume=False;node.set_editor_property('node_title','Clustered building %02d - road masks'%mi)
 spawner,ss=g.add_node_of_type(u.PCGStaticMeshSpawnerSettings);ss.set_editor_property('execute_on_gpu',False);ss.set_mesh_selector_type(u.PCGMeshSelectorWeighted);selector=ss.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False)
 entry=u.PCGMeshSelectorWeightedEntry();desc=entry.get_editor_property('descriptor');desc.set_editor_property('static_mesh',templates[mi]);desc.set_editor_property('override_materials',[templates[mi].get_material(i) for i in range(len(templates[mi].static_materials))]);body=desc.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);desc.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',desc);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);g.add_edge(node,'Out',spawner,'In')
assert ae.save_loaded_asset(g)
for a in list(sub.get_all_level_actors()):
 if a.actor_has_tag('L2PCGBuildings'):sub.destroy_actor(a)
volume=sub.spawn_actor_from_class(u.PCGVolume,u.Vector());volume.set_actor_label('PCG_L2_ClusteredBuildings');volume.set_folder_path('L2/EnvironmentExtension/PCGBuildings');volume.tags=[u.Name('L2PCGBuildings')];pc=volume.get_component_by_class(u.PCGComponent);pc.set_graph(g);pc.generate_local(True)
(out/'sampling.json').write_text(json.dumps(dict(seed=20261104,target=48,roads=roads,masks=masks,placements=placements),indent=2),encoding='utf8')
state={'start':time.monotonic(),'done':False}
def tick(dt):
 if state['done'] or time.monotonic()-state['start']<15:return
 comps=[c for c in volume.get_components_by_class(u.InstancedStaticMeshComponent) if c.get_instance_count()>0];count=sum(c.get_instance_count() for c in comps)
 if count!=48:
  if time.monotonic()-state['start']<120:return
  (out/'error.txt').write_text('Expected 48 PCG instances, got '+str(count));u.log_error('L2_PCG_GENERATION_FAILED '+str(count));u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor();return
 state['done']=True
 try:
  for c in comps:c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  for a in actors:
   if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
  for i,p in enumerate(polys):
   assert not any(overlap(p,rect(r)) for r in roads+masks)
   assert not any(overlap(p,q) for q in polys[:i])
  for a in old:sub.destroy_actor(a)
  assert ls.save_current_level()
  nearest=[]
  for i,p in enumerate(placements):nearest.append(min(math.hypot(p['x']-q['x'],p['y']-q['y']) for j,q in enumerate(placements) if j!=i))
  report=dict(graph=gpath,seed=20261104,pcg_building_instances=count,template_count=8,near_buildings_before=32,near_buildings_after=48,retained_far_buildings=6,road_mask_count=len(roads),road_and_building_overlap_checks_pass=True,nearest_center_distance_cm=[min(nearest),max(nearest)],preserved_actors=len(protected),gameplay_and_sky_unchanged=True,generated_collision=False,method='Seeded Gaussian clusters with oriented whole-building footprints; CPU PCG CreatePoints -> StaticMeshSpawner')
  (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8');u.log('L2_PCG_BUILDINGS_OK '+str(report))
 except Exception:
  (out/'error.txt').write_text(traceback.format_exc());u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)




