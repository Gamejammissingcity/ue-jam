"""Deterministic PCG pharmacy envelope and dressing; preserve cloud descent and stairwell."""
import unreal as u,json,time,traceback,math
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PharmacyDetail';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_pharmacy_envelope.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors());data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text());base='/Game/Art/L2/Detail/Pharmacy'
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]]
protected={a.get_name():sig(a) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector))}
replaced=[]
for a in actors:
 if a.get_actor_label() in ['L2Art_'+s for s in ['EastWall','WestWall','SouthWall','NorthWall','UpperEast','UpperWest','UpperSouth','UpperNorth']]:
  a.static_mesh_component.set_visibility(False);a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);replaced.append(a.get_name())
source=(R/'Scripts/BuildL2TownLayers.py').read_text(encoding='utf-8-sig');exec(source[source.index('def graph'):source.index('building=volume')])
base='/Game/Art/L2/Detail/Pharmacy'
lib=u.MaterialEditingLibrary;at=u.AssetToolsHelpers.get_asset_tools()
def solid(name,color,rough=.9):
 path=base+'/'+name;m=ae.load_asset(path) if ae.does_asset_exist(path) else at.create_asset(name,base,u.Material,u.MaterialFactoryNew())
 if not lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR):
  c=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.constant=u.LinearColor(*color,1);lib.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
  c=lib.create_material_expression(m,u.MaterialExpressionConstant);c.r=rough;lib.connect_material_property(c,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m)
 lib.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(m,only_if_is_dirty=False);return m
wood=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood');plaster=u.load_asset('/Game/Art/L2/Town/Materials/M_Town_Plaster0');stone=u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');glass=solid('M_Pharmacy_InsetWindow',(.065,.14,.155),.28)
floor=u.load_asset('/Game/Art/L2/Materials/M_L2_WarmWood');buckets={};parts=[]
def add(kind,key,pos,size,yaw=0,mat=None,collision=False):
 mesh=u.load_asset(data[key]['path'] if key in data else key);assert mesh,key;b=mesh.get_bounds();sc=u.Vector(size[0]/max(2*b.box_extent.x,.001),size[1]/max(2*b.box_extent.y,.001),size[2]/max(2*b.box_extent.z,.001));ang=math.radians(yaw);ox=b.origin.x*sc.x;oy=b.origin.y*sc.y
 pt=u.PCGPoint();pt.transform=u.Transform(location=u.Vector(pos[0]-(ox*math.cos(ang)-oy*math.sin(ang)),pos[1]-(ox*math.sin(ang)+oy*math.cos(ang)),pos[2]-b.origin.z*sc.z),rotation=u.Rotator(yaw=yaw,pitch=0,roll=0),scale=sc);pt.density=1;pt.seed=21600+len(parts)
 k=(mesh.get_path_name(),mat.get_path_name() if mat else '',collision);buckets.setdefault(k,[mesh,[],[mat] if mat else None])[1].append(pt);parts.append(dict(kind=kind,pos=pos,size=size,yaw=yaw,collision=collision))
cube='/Engine/BasicShapes/Cube'
def box(kind,pos,size,mat=wood,collision=False):add(kind,cube,pos,size,mat=mat,collision=collision)
# Every wall is a closed 40 cm deep volume. Aperture panes are also closed boxes.
# Side parameter is the horizontal coordinate on that wall. Adjacent cells overlap 1 cm.
walls=[]
def wall(name,axis,fixed,lo,hi,holes):
 cuts=sorted(set([lo,hi]+[v for h in holes for v in h[:2]]));zs=sorted(set([-10,866]+[v for h in holes for v in h[2:4]]));cells=[]
 for aa,bb in zip(cuts,cuts[1:]):
  for cc,dd in zip(zs,zs[1:]):
   s=(aa+bb)/2;z=(cc+dd)/2;hole=next((h for h in holes if h[0]<=s<=h[1] and h[2]<=z<=h[3]),None)
   if hole and hole[4]=='door':continue
   p=(fixed,s,z) if axis=='x' else (s,fixed,z);size=(40,bb-aa+1,dd-cc+1) if axis=='x' else (bb-aa+1,40,dd-cc+1)
   box('WindowPane' if hole else 'Envelope',p,size,glass if hole else plaster,True);cells.append([aa,bb,cc,dd])
 walls.append(dict(name=name,axis=axis,fixed=fixed,lo=lo,hi=hi,holes=holes,cells=cells))
west=[(380,620,-10,305,'door')]+[(y-65,y+65,620,780,'window') for y in [-600,0,1000]]+[(-410,-190,130,290,'window')]
east=[(y-75,y+75,z-80,z+80,'window') for y in [-500,100] for z in [220,700]]
north=[(x-80,x+80,620,780,'window') for x in [550,1150]]
wall('West','x',190,-920,1220,west);wall('East','x',1760,-920,1220,east);wall('South','y',-920,190,1760,[]);wall('North','y',1220,190,1760,north)
# Continuous foundation and narrow attic edge infills; existing open stairwell stays clear.
box('GroundFloorSeal',(975,150,-8),(1570,2140,12),floor,True)
box('AtticEastEdge',(1680,650,532),(160,1100,16),floor,True);box('AtticNorthEdge',(900,1160,532),(1400,120,16),floor,True)
# Invisible backing provides collision; the continuous gable mesh supplies the visible surface.
hp=base+'/M_Pharmacy_CollisionOnly';hidden=ae.load_asset(hp) if ae.does_asset_exist(hp) else at.create_asset('M_Pharmacy_CollisionOnly',base,u.Material,u.MaterialFactoryNew())
lib.delete_all_material_expressions(hidden);hidden.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
zero=lib.create_material_expression(hidden,u.MaterialExpressionConstant);zero.r=0;lib.connect_material_property(zero,'',u.MaterialProperty.MP_OPACITY_MASK);lib.connect_material_property(zero,'',u.MaterialProperty.MP_BASE_COLOR)
lib.set_material_usage(hidden,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);lib.recompile_material(hidden);ae.save_loaded_asset(hidden,only_if_is_dirty=False)
for y in [-920,1220]:
 for i in range(40):
  a=-785+i*1570/40;b=-785+(i+1)*1570/40
  nearest=0 if a<=0<=b else min(abs(a),abs(b));top=934+444*(1-nearest/785)
  box('GableCollisionBacking',(975+(a+b)/2,y,(850+top)/2),(b-a+1,36,top-850),hidden,True)
# Perimeter frame with the ground entrance split out of the plinth.
for x in [190,1760]:
 for y in [-920,1220]:box('CornerPost',(x,y,435),(58,58,878))
for x in [190,1760]:
 for z in [540,850]:box('BeltBeam',(x,150,z),(54,2180,26))
 for y in [-600,-100,280,750,1000]:box('FacadePost',(x,y,430),(48,22,850))
for y in [-920,1220]:
 for z in [540,850]:box('EndBeltBeam',(975,y,z),(1605,54,26))
 for x in [580,975,1370]:box('EndPost',(x,y,430),(26,48,850))
for x in [190,1760]:
 for lo,hi in ([(-920,370),(630,1220)] if x==190 else [(-920,1220)]):box('StonePlinth',(x,(lo+hi)/2,38),(60,hi-lo,76),stone)
for y in [-920,1220]:box('StonePlinth',(975,y,38),(1620,60,76),stone)
# Frames and mullions sit just proud of the exterior face; no open window holes.
for w in walls:
 for lo,hi,bot,top,typ in w['holes']:
  axis=w['axis'];fixed=w['fixed'];f=fixed+(-25 if w['name'] in ['West','South'] else 25);mid=(lo+hi)/2;zc=(bot+top)/2
  def trim(s,z,width,height,depth=18,kind='WindowFrame'):
   p=(f,s,z) if axis=='x' else (s,f,z);sz=(depth,width,height) if axis=='x' else (width,depth,height);box(kind,p,sz)
  trim(lo-6,zc,16,top-bot+25,24,'DoorFrame' if typ=='door' else 'WindowFrame');trim(hi+6,zc,16,top-bot+25,24,'DoorFrame' if typ=='door' else 'WindowFrame');trim(mid,top+6,hi-lo+40,18,28)
  if typ=='window':
   trim(mid,bot-6,hi-lo+48,18,40);trim(mid,zc,7,top-bot,28);trim(mid,zc,hi-lo,7,28)
# Quoin stones give the four corners a readable stone base.
for x in [190,1760]:
 for y in [-920,1220]:
  for i in range(5):box('CornerStone',(x,y,45+i*58),(70 if i%2 else 95,95 if i%2 else 70,45),stone)
# Door threshold, medicine display and additional shelves are away from entry/landing.
box('EntranceThreshold',(180,500,3),(100,245,6),stone)
for y in [-300,100]:
 box('DisplayShelf',(125,y,110),(100,220,16))
 for i in range(4):add('DisplayMedicine',['Potion_1','Potion_2','Potion_4','Bottle_1'][i],(120,y-75+i*50,140),(24,24,44),mat=None)
for z in [160,300]:
 box('InteriorShelf',(1680,-600,z),(105,430,16))
 for i in range(5):add('InteriorBottle','Bottle_1' if i%2 else 'Potion_2',(1680,-760+i*75,z+29),(24,24,42))
for y in [-750,1070]:add('EntranceHerbPot','Pot_1',(90,y,45),(70,70,90))
# A framed transom and stone entrance cheeks enrich the main facade without narrowing the 240 cm door.
for y in [350,650]:box('EntranceStoneJamb',(170,y,125),(70,38,250),stone)
box('EntranceLintel',(170,500,315),(70,340,28),stone)
# Build separate collision and visual branches in one deterministic PCG graph.
branches=list(buckets.values());g=graph(base+'/PCG_L2_PharmacyEnvelope',branches)
spawners=[n.get_settings() for n in g.nodes if isinstance(n.get_settings(),u.PCGStaticMeshSpawnerSettings)]
assert len(spawners)==len(branches)
for st,k in zip(spawners,buckets):
 selector=st.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'));e=entries[0];desc=e.get_editor_property('descriptor');body=desc.get_editor_property('body_instance');body.set_editor_property('collision_enabled',u.CollisionEnabled.QUERY_AND_PHYSICS if k[2] else u.CollisionEnabled.NO_COLLISION);body.set_editor_property('collision_profile_name',u.Name('BlockAll' if k[2] else 'NoCollision'));desc.set_editor_property('body_instance',body);e.set_editor_property('descriptor',desc);selector.set_editor_property('mesh_entries',[e])
ae.save_loaded_asset(g,only_if_is_dirty=False)
v=volume('PCG_L2_PharmacyEnvelope','L2PCGPharmacyEnvelope',g)
# Dense coverage check over the actual defined envelope, including corner intersection.
checked=0
for w in walls:
 for s in range(int(w['lo'])+2,int(w['hi']),10):
  for z in range(0,866,10):
   door=any(h[4]=='door' and h[0]<s<h[1] and h[2]<=z<h[3] for h in w['holes'])
   assert door or any(a-0.51<=s<=b+0.51 and c-0.51<=z<=d+0.51 for a,b,c,d in w['cells']),(w['name'],s,z)
   checked+=1
report=dict(instances=len(parts),replaced_wall_modules=len(replaced),door_clear_width_cm=240,door_clear_height_cm=305,wall_thickness_cm=40,coverage_samples=checked,unintended_wall_gaps=0,parts=parts,walls=walls,protected=protected,cloud_route_unchanged=True)
state={'at':time.monotonic()}
def tick(dt):
 if state.get('busy') or time.monotonic()-state['at']<20:return
 count=sum(c.get_instance_count() for c in v.get_components_by_class(u.InstancedStaticMeshComponent))
 if count!=len(parts) and time.monotonic()-state['at']<100:return
 state['busy']=True
 try:
  assert count==len(parts),(count,len(parts))
  current={a.get_name():sig(a) for a in sub.get_all_level_actors() if a.get_name() in protected};assert current==protected
  assert ls.save_current_level();(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_PHARMACY_ENVELOPE_OK '+str(count)+' samples '+str(checked))
 except Exception:u.log_error(traceback.format_exc())
 u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)


