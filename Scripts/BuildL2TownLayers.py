"""PCG town layers, controlled building mix and road-safe facade dressing."""
import unreal as u,json,math,random,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_layers_mix_edges.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
baseline=out/'before-layers-layout.json'
if not baseline.exists():baseline.write_text((out/'streetfront-report.json').read_text())
d=json.loads(baseline.read_text());source=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(source[source.index('def rect'):source.index('rng=random.Random')])
base='/Game/Art/L2/PCGBuildings';meshes=[u.load_asset(base+'/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)];roads=d['road_polygons'];masks=d['gameplay_masks'];rng=random.Random(20261107)
actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return tuple(round(v,3) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z])+(a.get_actor_enable_collision(),)
protected={a.get_name():sig(a) for a in actors if not a.actor_has_tag('L2PCGBuildings') and not a.actor_has_tag('L2PCGStreetEdges')}
placements=[];polys=[];buckets=[[] for _ in meshes];quotas={'residential':24,'merchant':14,'narrow':8,'tower':2};counts={k:0 for k in quotas}
front=[p for p in d['placements'] if p['role'].startswith('Front_')];back=[p for p in d['placements'] if not p['role'].startswith('Front_')]
def make(old,kind,role,x=None,y=None,yaw=None):
 mi={'residential':rng.choice([0,4]),'merchant':rng.choice([1,5]),'narrow':rng.choice([2,6]),'tower':rng.choice([3,7])}[kind]
 ob=meshes[old['template']].get_bounds();b=meshes[mi].get_bounds();xy=min(ob.box_extent.x*old['scale']/b.box_extent.x,ob.box_extent.y*old['scale']/b.box_extent.y)*.98
 xy=max(.55,min(1.02,xy));height={'residential':rng.uniform(820,1100),'merchant':rng.uniform(520,700),'narrow':rng.uniform(1050,1280),'tower':rng.uniform(1450,1650)}[kind];sz=height/(b.box_extent.z*2)
 angle=old['yaw'] if yaw is None else yaw;co=math.cos(math.radians(angle));si=math.sin(math.radians(angle))
 if x is None:
  oc=math.cos(math.radians(old['yaw']));os=math.sin(math.radians(old['yaw']));cx=old['x']+old['scale']*(ob.origin.x*oc-ob.origin.y*os);cy=old['y']+old['scale']*(ob.origin.x*os+ob.origin.y*oc);x=cx-xy*(b.origin.x*co-b.origin.y*si);y=cy-xy*(b.origin.x*si+b.origin.y*co)
 poly=[(x+xy*(xx*co-yy*si),y+xy*(xx*si+yy*co)) for xx,yy in [(b.origin.x-b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y-b.box_extent.y),(b.origin.x+b.box_extent.x,b.origin.y+b.box_extent.y),(b.origin.x-b.box_extent.x,b.origin.y+b.box_extent.y)]]
 if any(overlap(poly,r,75) for r in roads) or any(overlap(poly,rect(m)) for m in masks) or any(overlap(poly,p,80) for p in polys):return False
 z=-40-(b.origin.z-b.box_extent.z)*sz;p=dict(template=mi,kind=kind,role=role,x=x,y=y,z=z,yaw=angle,scale=xy,scale_z=sz,height_cm=height,footprint=poly)
 point=u.PCGPoint();point.transform=u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(pitch=0,yaw=angle,roll=0),scale=u.Vector(xy,xy,sz));point.seed=20261107+len(placements)*113;point.density=1;buckets[mi].append(point);placements.append(p);polys.append(poly);counts[kind]+=1;return True
for i,p in enumerate(front):
 kind='merchant' if i%3!=2 else 'residential'
 assert make(p,kind,p['role']),('front placement',i)
# Taller roofs sit behind the low shop fronts, with a lateral stagger rather than parallel rows.
second=0;remaining=[]
for i,p in enumerate(back):
 kind=next((k for k in ['residential','narrow','merchant','tower'] if counts[k]<quotas[k]),None);assert kind
 placed=False
 if i<18:
  for j in range(len(front)):
   f=placements[(i+j)%len(front)];a=math.radians(f['yaw']);nx=-math.sin(a);ny=math.cos(a)
   for distance in [950,1250,1550]:
    shift=rng.choice([-420,360,550]);x=f['x']+nx*distance+math.cos(a)*shift;y=f['y']+ny*distance+math.sin(a)*shift
    if make(p,kind,'SecondRow',x,y,f['yaw']+rng.uniform(-10,10)):second+=1;placed=True;break
   if placed:break
 if not placed:
  for _ in range(8):
   if make(p,kind,'Background'):placed=True;break
 if not placed:remaining.append(p)
for p in remaining:
 placed=False
 for attempt in range(10000):
  kind=next(k for k in quotas if counts[k]<quotas[k]);x=rng.uniform(-8700,7500);y=rng.uniform(-5100,5000)
  if make(p,kind,'Background',x,y,rng.uniform(-180,180)):placed=True;break
 assert placed,'no background position'
assert len(placements)==48 and counts==quotas,(len(placements),counts)
def graph(path,branches):
 g=ae.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset('/PCG/GraphTemplates/TPL_Showcase_RuntimeGrassGPU',path)
 for n in list(g.nodes):g.remove_node(n)
 g.set_editor_property('is_template',False);g.set_editor_property('use_hierarchical_generation',False)
 for mesh,points,mats in branches:
  if not points:continue
  n,st=g.add_node_of_type(u.PCGCreatePointsSettings);st.points_to_create=points;st.cull_points_outside_volume=False
  sn,ss=g.add_node_of_type(u.PCGStaticMeshSpawnerSettings);ss.set_editor_property('execute_on_gpu',False);ss.set_mesh_selector_type(u.PCGMeshSelectorWeighted);selector=ss.get_editor_property('mesh_selector_parameters');selector.set_editor_property('use_attribute_material_overrides',False)
  entry=u.PCGMeshSelectorWeightedEntry();desc=entry.get_editor_property('descriptor');desc.set_editor_property('static_mesh',mesh)
  if mats:desc.set_editor_property('override_materials',mats)
  body=desc.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.NO_COLLISION);desc.set_editor_property('body_instance',body);entry.set_editor_property('descriptor',desc);entry.weight=1;selector.set_editor_property('mesh_entries',[entry]);g.add_edge(n,'Out',sn,'In')
 ae.save_loaded_asset(g);return g
def volume(label,tag,g):
 for a in list(sub.get_all_level_actors()):
  if a.actor_has_tag(tag):sub.destroy_actor(a)
 v=sub.spawn_actor_from_class(u.PCGVolume,u.Vector());v.set_actor_label(label);v.tags=[u.Name(tag)];v.set_folder_path('L2/EnvironmentExtension/PCGBuildings');pc=v.get_component_by_class(u.PCGComponent);pc.set_graph(g);pc.generate_local(True);return v
building=volume('PCG_L2_LayeredBuildings','L2PCGBuildings',graph(base+'/PCG_L2_ClusteredBuildings',[(m,p,None) for m,p in zip(meshes,buckets)]))
# Separate PCG graph for facade edging; full footprint checks keep every prop out of the road and play masks.
assets={'grass':('/Game/Art/Quaternius/Nature/Meshes/SM_Grass_Common_Short','/Game/Art/L1/Materials/NatureCel/MI_Nature_Grass'),'pebble':('/Game/Art/Quaternius/Nature/Meshes/SM_Pebble_Round_1','/Game/Art/L1/Materials/NatureCel/MI_Nature_PathRocks'),'soil':('/Engine/BasicShapes/Sphere','/Game/Art/L1/Materials/NatureCel/MI_Ground_Soil'),'step':('/Engine/BasicShapes/Cube','/Game/Art/L2/Town/Materials/M_Town_StoneMass')}
exec((R/'Scripts/L2InteriorMasks.py').read_text(encoding='utf-8-sig'))
interior_polys=house_interiors(dict(placements=placements),json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text(encoding='utf-8-sig')))
branches=[];edgecounts={};edgecoords=[]
for kind,(meshpath,matpath) in assets.items():
 mesh=u.load_asset(meshpath);parent=u.load_asset(matpath);mp=base+'/Edges/M_Edge_'+kind
 mat=ae.load_asset(mp) if ae.does_asset_exist(mp) else ae.duplicate_asset(matpath,mp);assert mat
 # Duplicate the material parent for instances so L1 originals are never changed by usage compilation.
 if isinstance(mat,u.MaterialInstanceConstant):
  par=mat.parent;pp=base+'/Edges/M_EdgeParent_'+kind
  local=ae.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(par.get_path_name(),pp);u.MaterialEditingLibrary.set_material_instance_parent(mat,local);u.MaterialEditingLibrary.set_material_usage(local,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(local,only_if_is_dirty=False)
 else:u.MaterialEditingLibrary.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
 ae.save_loaded_asset(mat,only_if_is_dirty=False);points=[]
 for i,p in enumerate(placements):
  b=meshes[p['template']].get_bounds();a=math.radians(p['yaw']);co=math.cos(a);si=math.sin(a)
  for j in range(3 if kind in ['grass','pebble'] else 1):
   xx=b.origin.x*p['scale']+rng.uniform(-.32,.32)*b.box_extent.x*2*p['scale'];yy=(b.origin.y-b.box_extent.y)*p['scale']-rng.uniform(22,50)
   x=p['x']+xx*co-yy*si;y=p['y']+xx*si+yy*co
   size={'grass':(65,55,rng.uniform(22,40)),'pebble':(28,22,9),'soil':(150,75,6),'step':(110,60,15)}[kind];sx,sy,sz=size
   poly=[(x+dx*co-dy*si,y+dx*si+dy*co) for dx,dy in [(-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)]]
   if kind=='grass' and any(overlap(poly,room) for room in interior_polys):continue
   if any(overlap(poly,r,10) for r in roads) or any(overlap(poly,rect(m)) for m in masks):continue
   if any(k!=i and overlap(poly,other,10) for k,other in enumerate(polys)):continue
   mb=mesh.get_bounds();scale=u.Vector(sx/(mb.box_extent.x*2),sy/(mb.box_extent.y*2),sz/(mb.box_extent.z*2));z=-39-(mb.origin.z-mb.box_extent.z)*scale.z
   pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(x,y,z),rotation=u.Rotator(pitch=0,yaw=p['yaw'],roll=0),scale=scale);pt.seed=20261107+len(edgecoords);pt.density=1;points.append(pt);edgecoords.append(dict(kind=kind,x=x,y=y,footprint=poly))
 branches.append((mesh,points,[mat]));edgecounts[kind]=len(points)
edges=volume('PCG_L2_FacadeEdges','L2PCGStreetEdges',graph(base+'/PCG_L2_FacadeEdges',branches))
state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<20:return
 bc=sum(c.get_instance_count() for c in building.get_components_by_class(u.InstancedStaticMeshComponent));ec=sum(c.get_instance_count() for c in edges.get_components_by_class(u.InstancedStaticMeshComponent))
 if (bc!=48 or ec!=len(edgecoords)) and time.monotonic()-state['at']<120:return
 state['busy']=True
 try:
  assert bc==48 and ec==len(edgecoords),(bc,ec)
  for a in actors:
   if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
  assert ls.save_current_level()
  d.update(placements=placements,front_row=len(front),second_row=second,type_counts=counts,edge_counts=edgecounts,edge_instances=ec,seed=20261107,building_overlap=0,road_overlap=0)
  (out/'streetfront-report.json').write_text(json.dumps(d,indent=2));(out/'layers-edges-report.json').write_text(json.dumps(dict(buildings=bc,front_row=len(front),second_row=second,type_counts=counts,edge_counts=edgecounts,edge_instances=ec,road_overlap=0,preserved_actors=len(protected),pcg_graphs=[base+'/PCG_L2_ClusteredBuildings',base+'/PCG_L2_FacadeEdges']),indent=2));u.log('L2_LAYERS_EDGES_OK '+str(counts)+' second='+str(second)+' edges='+str(edgecounts))
 except Exception:u.log_error(traceback.format_exc());(out/'layers-error.txt').write_text(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
