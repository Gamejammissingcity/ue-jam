"""PCG planting pilot and walkable relief limited to two near street blocks."""
import unreal as u,json,math,random,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/VegetationPilot';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);at=u.AssetToolsHelpers.get_asset_tools();assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_vegetation_pilot.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [round(v,4) for v in (p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z)]+[a.get_actor_enable_collision()]
protected={a.get_name():sig(a) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector,u.PlayerStart))}
for a in actors:
 if a.actor_has_tag('L2PilotTerrain'):sub.destroy_actor(a)
base='/Game/Art/L2/VegetationPilot';d=json.loads((R/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text());layout=json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text());src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')]);src=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(src[src.index('def rect'):src.index('rng=random.Random')]);exec((R/'Scripts/L2InteriorMasks.py').read_text(encoding='utf-8-sig'));rooms=house_interiors(d,layout)
f=R/'SourceArt/L2/PCGBuildings/village-infill-report.json'
if f.exists():rooms+=house_interiors(json.loads(f.read_text()),layout,False)[1:]
def inside(x,y,p):
 c=False;j=len(p)-1
 for i in range(len(p)):
  a,b=p[i],p[j]
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
  j=i
 return c
def dist(x,y,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(1,dx*dx+dy*dy)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
def roomdist(x,y):return min([0 if inside(x,y,p) else min(dist(x,y,a,b) for a,b in zip(p,p[1:]+p[:1])) for p in rooms])
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def height(x,y):
 if -2350<x<1800 and -1800<y<1800:return 0
 edge=smooth((abs(y)-1850)/550)*smooth((3500-abs(y))/600)*smooth((2300-abs(x))/550)
 return edge*(42+10*math.sin(x/900))*smooth(roomdist(x,y)/220)
cs=(R/'Scripts/BuildL2PCGStreetfront.py').read_text(encoding='utf-8-sig');controls=[];exec(cs[cs.index('def curve'):cs.index('paths=[')])
roads=[]
for name,cp,side,target in d['road_paths']:
 pts=curve(cp)
 for a,b in zip(pts,pts[1:]):roads.append((a,b,125 if 'Alley' in name else 225))
def roaddist(x,y):return min(dist(x,y,a,b)-w for a,b,w in roads)
interactions=[(a.get_actor_location().x,a.get_actor_location().y) for a in actors if isinstance(a,(u.WMNode,u.PlayerStart))]
clouds=[]
for a in actors:
 if isinstance(a,u.WML2CloudPiece) and not a.get_actor_label().startswith('Distant'):
  p,e=a.get_actor_bounds(False)
  if p.z-e.z<1600:clouds.append((p.x,p.y,e.x+220,e.y+220))
def safe(x,y,r=0):return roomdist(x,y)>r+35 and all(math.hypot(x-a,y-b)>260+r for a,b in interactions) and all(abs(x-a)>ex+r or abs(y-b)>ey+r for a,b,ex,ey in clouds)
# Local copies only: retain L1 originals.
def localmat(path,name):
 target=base+'/Materials/'+name;m=ae.load_asset(target) if ae.does_asset_exist(target) else ae.duplicate_asset(path,target)
 if isinstance(m,u.MaterialInstance):
  parent=m.get_editor_property('parent');pp=base+'/Materials/'+name+'_Parent';pm=ae.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(parent.get_path_name(),pp);u.MaterialEditingLibrary.set_material_instance_parent(m,pm);u.MaterialEditingLibrary.set_material_usage(pm,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(pm,only_if_is_dirty=False)
 else:u.MaterialEditingLibrary.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
 ae.save_loaded_asset(m,only_if_is_dirty=False);return m
meadow=localmat('/Game/Art/L1/Materials/NatureCel/MI_Ground_Meadow','MI_PilotMeadow');stone=u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm')
# Gridded closed strips: road and meadow share the same smooth height field.
verts={'grass':[],'road':[]};faces={'grass':[],'road':[]};samples=[]
for side in [-1,1]:
 for x in range(-2200,2200,80):
  for yy in range(1840,3440,80):
   y=side*yy;cx=x+40;cy=y+side*40
   if roomdist(cx,cy)<95:continue
   kind='road' if roaddist(cx,cy)<0 else 'grass'
   if kind=='grass' and roaddist(cx,cy)>720:continue
   vs=verts[kind];fs=faces[kind];k=len(vs)+1
   for xx,yyy in [(x,y),(x+80,y),(x+80,y+side*80),(x,y+side*80)]:vs.append((xx,-yyy,-29+height(xx,yyy)))
   fs.extend([(k,k+1,k+2),(k,k+2,k+3)] if side>0 else [(k,k+2,k+1),(k,k+3,k+2)])
   samples.append((cx,cy,-29+height(cx,cy),kind))
for kind in verts:
 p=out/('SM_Pilot_'+kind+'.obj');vs=verts[kind];p.write_text('\n'.join(['o SM_Pilot_'+kind]+['v %.4f %.4f %.4f'%v for v in vs]+['vt %.4f %.4f'%(v[0]/250,v[1]/250) for v in vs]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces[kind]]))
 t=u.AssetImportTask();t.filename=str(p);t.destination_path=base+'/Meshes';t.destination_name='SM_Pilot_'+kind;t.automated=True;t.save=True;t.replace_existing=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;t.options=opt;at.import_asset_tasks([t]);assert t.imported_object_paths;m=u.load_asset(t.imported_object_paths[0]);body=m.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True);u.get_editor_subsystem(u.StaticMeshEditorSubsystem).enable_section_collision(m,True,0,0);u.get_editor_subsystem(u.StaticMeshEditorSubsystem).remove_collisions(m);ae.save_loaded_asset(m,only_if_is_dirty=False)
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L2Pilot_Terrain_'+kind);a.tags=[u.Name('L2PilotTerrain')];a.set_folder_path('L2/VegetationPilot');c=a.static_mesh_component;c.set_static_mesh(m);c.set_material(0,meadow if kind=='grass' else stone);c.set_collision_profile_name('BlockAll')
# Continuous bands with irregular density; shrubs and trees remain outside the lane.
rng=random.Random(20261125);records=[];buckets={};treecount=0
assets=[('Grass_Common_Short','Grass',(75,90,38)),('Grass_Common_Tall','Grass',(65,80,65)),('Clover_2','Grass',(55,60,20)),('Fern_1','Leaves',(85,75,60)),('Bush_Common','Leaves',(150,135,120)),('Flower_3_Group','Flowers',(55,60,35))]
def plant(name,matkey,pos,size,yaw):
 mesh=u.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+name);b=mesh.get_bounds();sc=u.Vector(size[0]/(b.box_extent.x*2),size[1]/(b.box_extent.y*2),size[2]/(b.box_extent.z*2));angle=math.radians(yaw);ox=b.origin.x*sc.x;oy=b.origin.y*sc.y;pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(pos[0]-ox*math.cos(angle)+oy*math.sin(angle),pos[1]-ox*math.sin(angle)-oy*math.cos(angle),pos[2]-(b.origin.z-b.box_extent.z)*sc.z),rotation=u.Rotator(yaw=yaw,pitch=0,roll=0),scale=sc);pt.density=1;pt.seed=92500+len(records);key=(name,matkey);buckets.setdefault(key,[mesh,[]])[1].append(pt);records.append(dict(mesh=name,pos=pos,size=size))
for side in [-1,1]:
 for x in range(-2100,2100,55):
  for yy in range(1900,3300,55):
   xx=x+rng.uniform(-24,24);y=side*(yy+rng.uniform(-24,24));rd=roaddist(xx,y)
   if rd<25 or rd>640 or not safe(xx,y,45) or rng.random()<.22:continue
   i=rng.choices(range(6),[49,22,15,7,5,2])[0];name,mk,size=assets[i];s=rng.uniform(.75,1.2)
   if i==4 and rd<180:continue
   plant(name,mk,(xx,y,-28+height(xx,y)),tuple(v*s for v in size),rng.uniform(-180,180))
# Both sides of the entrance stay level and keep the threshold clear.
for cy in [-650,1040]:
 for i in range(45):
  x=rng.uniform(-140,60);y=cy+rng.uniform(-120,120)
  if not safe(x,y,35) or 300<y<710:continue
  name,mk,size=assets[rng.choice([0,0,1,2,3])];plant(name,mk,(x,y,2),size,rng.uniform(-180,180))
tree_sites=[]
for target in [(-1900,1930),(-1900,-1950),(1400,3100),(1300,-3200)]:
 candidates=[(x,y) for x,y,z,k in samples if k=='grass' and safe(x,y,180) and roaddist(x,y)>220 and all(math.hypot(x-a,y-b)>800 for a,b in tree_sites)]
 if candidates:tree_sites.append(min(candidates,key=lambda p:math.hypot(p[0]-target[0],p[1]-target[1])))
for x,y in tree_sites:
 if safe(x,y,180) and roaddist(x,y)>220:
  name='CommonTree_'+str(1+treecount%3);plant(name,'Tree',(x,y,-28+height(x,y)),(430,430,850),rng.uniform(-180,180));treecount+=1
branches=[]
for (name,mk),(mesh,pts) in buckets.items():
 if mk=='Tree':mats=[localmat(s.material_interface.get_path_name(),'MI_Tree_'+str(i)+'_'+name) for i,s in enumerate(mesh.static_materials)]
 else:m=u.load_asset('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_'+mk);mats=[m]*len(mesh.static_materials)
 branches.append((mesh,pts,mats))
v=volume('PCG_L2_VegetationPilot','L2PCGVegetationPilot',graph(base+'/PCG_L2_VegetationPilot',branches));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records))
  actual={a.get_name():sig(a) for a in sub.get_all_level_actors() if a.get_name() in protected}
  changed={k:[v,actual.get(k)] for k,v in protected.items() if actual.get(k)!=v}
  assert not changed,changed
  assert all(height(x,y)==0 for x in range(-1800,1600,200) for y in range(-1600,1600,200));assert ls.save_current_level()
  (out/'report.json').write_text(json.dumps(dict(instances=count,trees=treecount,terrain_samples=samples,plantings=records,protected=protected,center_level=True,max_rise_cm=max(height(x,y) for x,y,z,k in samples)),indent=2));u.log('L2_VEGETATION_PILOT_OK '+str(count)+' trees='+str(treecount))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
