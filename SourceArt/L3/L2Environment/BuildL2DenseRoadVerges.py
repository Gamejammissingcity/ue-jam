"""PCG road verge clusters: preserve a clear central lane and interaction buffers."""
import unreal as u,json,math,random,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PCGBuildings';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_dense_road_verges.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
d=json.loads((out/'streetfront-report.json').read_text());base='/Game/Art/L2/PCGBuildings';src=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(src[src.index('def graph'):src.index('building=volume')])
ss=(R/'Scripts/BuildL2PCGBuildings.py').read_text(encoding='utf-8-sig');exec(ss[ss.index('def rect'):ss.index('rng=random.Random')])
cs=(R/'Scripts/BuildL2PCGStreetfront.py').read_text(encoding='utf-8-sig');controls=[];exec(cs[cs.index('def curve'):cs.index('paths=[')])
actors=list(sub.get_all_level_actors());rng=random.Random(20261111);lines=[];segments=[]
for name,cp,side,target in d['road_paths']:
 pts=curve(cp);half=125 if 'Alley' in name else 225
 lines.append((name,pts,half))
 for a,b in zip(pts,pts[1:]):segments.append((a,b,70 if half==125 else 110))
# Include approach paths around the playable courtyard, preserving a narrower but readable center lane.
for a,b in [((-1770,-650),(-2950,-900)),((470,500),(2500,800)),((-1050,-1600),(-1300,-2500)),((-550,1600),(-250,2400))]:
 pts=[(a[0]+(b[0]-a[0])*i/12,a[1]+(b[1]-a[1])*i/12) for i in range(13)];lines.append(('Approach',pts,270))
 for p,q in zip(pts,pts[1:]):segments.append((p,q,110))
interaction=[]
for a in actors:
 if isinstance(a,(u.WMNode,u.PlayerStart)):
  p=a.get_actor_location();interaction.append((p.x,p.y,260))
polys=[p['footprint'] for p in d['placements']]
exec((R/'Scripts/L2InteriorMasks.py').read_text(encoding='utf-8-sig'))
interior_polys=house_interiors(d,json.loads((R/'SourceArt/L2/TownExtension/dense-building-layout.json').read_text(encoding='utf-8-sig')))
def distance(x,y,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(.01,dx*dx+dy*dy)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
protected={a.get_name():(a.get_actor_location(),a.get_actor_rotation(),a.get_actor_scale3d(),a.get_actor_enable_collision()) for a in actors if not a.actor_has_tag('L2PCGRoadVerges')}
assets=[('ShortGrass','Grass_Common_Short','Grass',(85,110,45)),('TallGrass','Grass_Common_Tall','Grass',(75,95,80)),('Clover','Clover_2','Grass',(60,65,18)),('Flowers','Flower_3_Group','Flowers',(65,65,40)),('Fern','Fern_1','Leaves',(75,70,45)),('Bush','Bush_Common','Leaves',(170,145,105)),('Rock','Rock_Medium_1','Rocks',(180,145,95)),('Pebble','Pebble_Round_2','PathRocks',(42,33,15))]
pointsby={k:[] for k,_,_,_ in assets};records=[];clusters=[]
for name,pts,half in lines:
 walked=0;nextat=rng.uniform(30,160)
 for i,(p,q) in enumerate(zip(pts,pts[1:])):
  length=math.dist(p,q);walked+=length
  if walked<nextat:continue
  nextat=walked+rng.uniform(180,300)
  if rng.random()<.12:continue
  angle=math.atan2(q[1]-p[1],q[0]-p[0]);co=math.cos(angle);si=math.sin(angle)
  for side in [-1,1]:
   if rng.random()<.12:continue
   offset=half+rng.uniform(-10,165);cx=p[0]-si*offset*side;cy=p[1]+co*offset*side;clusters.append((cx,cy))
   kinds=['ShortGrass']*10+['TallGrass']*5+['Clover']*3+['Pebble']*5
   if rng.random()<.55:kinds+=['Flowers']*3
   if rng.random()<.25:kinds+=['Fern']
   if rng.random()<.3:kinds+=['Bush']
   if rng.random()<.45:kinds+=['Rock']
   for kind in kinds:
    info=next(a for a in assets if a[0]==kind);size=info[3];s=rng.uniform(.85,1.45);sx,sy,sz=[v*s for v in size];x=cx+rng.uniform(-160,160);y=cy+rng.uniform(-135,135);radius=math.hypot(sx,sy)/2
    if any(distance(x,y,a,b)<clear+radius for a,b,clear in segments):continue
    if any(math.hypot(x-xx,y-yy)<rr+radius for xx,yy,rr in interaction):continue
    if any(overlap(rect([x-radius,x+radius,y-radius,y+radius]),p,12) for p in polys+interior_polys):continue
    mesh=u.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+info[1]);mb=mesh.get_bounds();yaw=rng.uniform(-180,180);sc=u.Vector(sx/(mb.box_extent.x*2),sy/(mb.box_extent.y*2),sz/(mb.box_extent.z*2));ar=math.radians(yaw);ox=mb.origin.x*sc.x;oy=mb.origin.y*sc.y
    ground=1 if -1950<x<650 and -1750<y<1750 else -37
    point=u.PCGPoint();point.transform=u.Transform(location=u.Vector(x-ox*math.cos(ar)+oy*math.sin(ar),y-ox*math.sin(ar)-oy*math.cos(ar),ground-(mb.origin.z-mb.box_extent.z)*sc.z),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=sc);point.seed=20261111+len(records);point.density=1;pointsby[kind].append(point);records.append(dict(kind=kind,x=x,y=y,radius=radius,ground=ground))
branches=[]
for kind,meshname,matname,size in assets:
 mesh=u.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+meshname)
 # Preserve L1 material appearance using local copies; enable persistent PCG instancing on local parents.
 source='/Game/Art/L1/Materials/NatureCel/MI_Nature_'+matname
 if not ae.does_asset_exist(source):source='/Game/Art/Quaternius/Nature/Materials/M_'+matname
 dest=base+'/RoadVerges/MI_Verge_'+matname;mat=ae.load_asset(dest) if ae.does_asset_exist(dest) else ae.duplicate_asset(source,dest)
 if isinstance(mat,u.MaterialInstanceConstant):
  parent=mat.parent;pp=base+'/RoadVerges/M_VergeParent_'+matname;par=ae.load_asset(pp) if ae.does_asset_exist(pp) else ae.duplicate_asset(parent.get_path_name(),pp);u.MaterialEditingLibrary.set_material_instance_parent(mat,par);u.MaterialEditingLibrary.set_material_usage(par,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(par,only_if_is_dirty=False)
 else:u.MaterialEditingLibrary.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
 ae.save_loaded_asset(mat,only_if_is_dirty=False);branches.append((mesh,pointsby[kind],[mat]*len(mesh.static_materials)))
v=volume('PCG_L2_RoadVerges','L2PCGRoadVerges',graph(base+'/PCG_L2_RoadVerges',branches));state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(records) and time.monotonic()-state['at']<90:return
 state['busy']=True
 try:
  assert count==len(records),(count,len(records))
  for a in actors:
   if a.get_name() in protected:
    p,q,s,c=protected[a.get_name()];assert a.get_actor_location()==p and a.get_actor_rotation()==q and a.get_actor_scale3d()==s and a.get_actor_enable_collision()==c,a.get_actor_label()
  for rec in records:assert not any(distance(rec['x'],rec['y'],a,b)<clear+rec['radius'] for a,b,clear in segments)
  assert ls.save_current_level()
  (out/'road-verges-report.json').write_text(json.dumps(dict(instances=count,clusters=len(clusters),asset_counts={k:len(p) for k,p in pointsby.items()},clear_lane_cm=220,alley_clear_lane_cm=140,interaction_buffer_cm=260,new_collision=False,building_layout_unchanged=True,records=records),indent=2));u.log('L2_DENSE_ROAD_VERGES_OK '+str({k:len(p) for k,p in pointsby.items()}))
 except Exception:u.log_error(traceback.format_exc());(out/'road-verges-error.txt').write_text(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
