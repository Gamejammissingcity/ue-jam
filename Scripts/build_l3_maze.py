"""L3 frozen topology authoring; centimetres. Back up the map before running."""
import unreal as u
import math,json
from pathlib import Path
sub=u.get_editor_subsystem(u.EditorActorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
assert not any(a.actor_has_tag('L3_ReusableArt') for a in sub.get_all_level_actors()), 'L3 reusable art exists: restore the explicit pre-art backup before regenerating placeholders.'
for a in sub.get_all_level_actors():
    if isinstance(a,(u.StaticMeshActor,u.TextRenderActor,u.WMNode,u.WMDirector,u.PlayerStart,u.WML2CloudPiece,u.WML2CloudDirector,u.WML3Block)):
        sub.destroy_actor(a)
    elif isinstance(a,u.DirectionalLight):a.set_actor_rotation(u.Rotator(pitch=-45,yaw=-30),False)
    elif isinstance(a,u.PostProcessVolume):
        s=a.get_editor_property('settings')
        for k,vv in dict(override_auto_exposure_bias=True,auto_exposure_bias=-14,override_motion_blur_amount=True,motion_blur_amount=0).items():s.set_editor_property(k,vv)
        a.set_editor_property('settings',s)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',u.WMGameMode)
world.get_world_settings().set_editor_property('kill_z',-10000)
cube=u.load_asset('/Engine/BasicShapes/Cube');sphere=u.load_asset('/Engine/BasicShapes/Sphere')
mat={n:u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_'+n) for n in ['Stone','Platform','Cloud','Mirror','Target','Spring','Charge','Gold','Mist']}
manifest=[];route=[]
def v(p):return u.Vector(*p)
def pawn(p):return (p[0],p[1],p[2]+90)
def sign(text,p,world=-1,yaw=-90,size=38):
    a=sub.spawn_actor_from_class(u.TextRenderActor,v(p),u.Rotator(yaw=yaw));a.set_actor_label('L3_Sign_'+text);a.text_render.set_text(text);a.text_render.set_world_size(size);a.text_render.set_text_render_color(u.Color(245,240,220,255));a.set_folder_path('L3/Signs')
    a.set_editor_property('tags',[u.Name('NoCollision')]+([] if world<0 else [u.Name('Reality' if world==0 else 'Memory')]))
    return a
def box(id,p,size,color='Stone',world=1,flag='',group=0,orientation=0,target=False,timed=False,collision=True):
    if collision:
        a=sub.spawn_actor_from_class(u.WML3Block,v(p));c=a.get_editor_property('mesh')
        for k,val in dict(id=u.Name(id),world_filter=world,requires_flag=u.Name(flag),stair_group=group,orientation=orientation,target=target,timed=timed).items():a.set_editor_property(k,val)
    else:
        a=sub.spawn_actor_from_class(u.StaticMeshActor,v(p));c=a.static_mesh_component
        a.set_editor_property('tags',[u.Name('NoCollision')]+([] if world<0 else [u.Name('Reality' if world==0 else 'Memory')]))
    c.set_static_mesh(sphere if target else cube);c.set_material(0,mat[color]);a.set_actor_scale3d(v([x/100 for x in size]));c.set_collision_profile_name('BlockAll' if collision else 'NoCollision');a.set_actor_label(id);a.set_folder_path('L3/'+('Reality' if world==0 else 'Memory' if p[0]<27000 else 'Cloud'))
    manifest.append(dict(id=id,position=p,size=size,world=world,flag=flag,group=group,orientation=orientation,target=target));return a
def floor(id,p,size=(1000,1000),color='Stone',world=1,**kw):return box(id,(p[0],p[1],p[2]-40),(size[0],size[1],80),color,world,**kw)
def path(id,a,b,width=700,world=1,color='Platform',**kw):
    length=math.dist(a[:2],b[:2]);n=max(1,math.ceil(length/160),math.ceil(abs(b[2]-a[2])/30));yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    for i in range(n+1):
        t=i/n;p=tuple(a[j]+(b[j]-a[j])*t for j in range(3));o=floor(id+'_'+str(i),p,(length/n+30,width),color,world,**kw);o.set_actor_rotation(u.Rotator(yaw=yaw),False)
def node(id,p,world=1,kind='READABLE',safe=None,dest=1,yaw=0,third=False,cp=0,text=''):
    a=sub.spawn_actor_from_class(u.WML3Point,v(pawn(p)));a.set_actor_label(id);a.set_folder_path('L3/Interactions')
    for k,val in dict(id=u.Name(id),kind=getattr(u.WMKind,kind),world_filter=world,display_name=id,text=text,safe_point=v(pawn(safe or p)),destination_world=dest,arrival_yaw=yaw,arrival_third=third,cp_index=cp,extent=u.Vector(260,260,150)).items():a.set_editor_property(k,val)
    floor('Marker_'+id,p,(130,130),'Mirror' if kind=='MIRROR' else 'Gold',world,collision=False)
    sign(id,(p[0],p[1],p[2]+250),world);return a
def cp(n,p,world,third=False):return node('CP'+str(n),p,world,'CHECKPOINT',cp=n,third=third)
def target(id,p,world=1):box(id,p,(130,130,130),'Target',world,target=True);sign(id,(p[0],p[1],p[2]+120),world)
def step(p,action='',target='',second=.30,dash=.6):
    s=u.L2CloudTestStep()
    for k,val in dict(position=v(pawn(p)),action=action,target=u.Name(target),second_jump=second,dash_at=dash).items():s.set_editor_property(k,val)
    route.append(s)
def use(p,id,action='use'):step(p,action,id)

q=sub.spawn_actor_from_class(u.WMDirector,u.Vector());q.set_actor_label('L3_Quest');q.set_editor_property('chapter',3);q.set_editor_property('spawn_point',v((1700,8000,90)))
d=sub.spawn_actor_from_class(u.WML3MazeDirector,u.Vector());d.set_actor_label('L3_MazeDirector')
sub.spawn_actor_from_class(u.PlayerStart,v((1700,8000,90)),u.Rotator(yaw=0))

# Reality: diagram A. No surface connects R1 to the high terraces.
floor('R0_OldStreet',(1700,8000,0),(2600,1800),world=0);floor('R1_Fountain',(5200,8000,0),(2600,2200),world=0);path('OldStreet',(1700,8000,0),(5200,8000,0),900,0,'Stone')
floor('R2_Terrace',(2500,4800,1000),(1800,1300),world=0)
floor('R3_CanalCourt',(8500,7800,100),(2700,2100),world=0)
floor('R4_UpperDeck',(8000,4600,2200),(1800,1600),world=0)
floor('R5_TownCenter',(8300,1800,2000),(1800,1400),'Gold',0)
for i,(a,b) in enumerate(zip([(2500,4800,1000),(3400,5160,1000),(4000,5400,750),(5500,6200,450),(7000,7000,100)],[(3400,5160,1000),(4000,5400,750),(5500,6200,450),(7000,7000,100),(8500,7400,100)])):path('TerraceReturn_'+str(i),a,b,700,0,'Stone')
box('BrokenArch',(4900,4300,500),(900,500,1000),world=0)
box('ClosedMarket',(4700,2300,350),(1300,900,700),world=0)
node('FountainLever',(4900,8000,0),0,text='喷泉拉杆：恢复水面。')
box('FountainBasin',(5400,8500,45),(700,700,90),'Stone',0)
box('FountainWater',(5400,8500,95),(620,620,15),'Mirror',0,flag='L3_M5Active')
cp(1,(5200,8000,0),0)
node('M5',(5500,8000,0),0,'MIRROR',(19200,8000,0),1,180)
node('M7',(8500,7700,100),0,'MIRROR',(22400,8000,300),1,90)
cp(4,(8500,7400,100),0)
target('N3',(3200,4800,1250),0);target('N1',(9000,7600,290),0)
floor('N2_Ledge',(8000,8200,350),(700,650),'Platform',0);target('N2',(8000,8550,630),0)
node('TerraceGuide',(2600,4500,1000),0,text='先从露台击中 N3。沿台阶下降到水渠，N1 在地面，N2 需跳上橙色高台；若漏掉 N3，可沿台阶返回。')
node('M8b',(7700,4600,2200),0,'MIRROR',(29700,8000,1400),1,0,True)
node('M8c',(8300,4600,2200),0,'MIRROR',(22000,4200,2200),1,90)
node('R5Exit',(8700,1800,2000),0,'EXIT')

# Memory town: diagram B, plus returnable alley and miniature final map.
floor('M1_Hub',(19200,8000,0),(2600,1800));cp(2,(19200,8000,0),1)
node('M5Return',(19400,8000,0),1,'MIRROR',(5200,8000,0),0,0)
path('AlleyEntry',(19200,8000,0),(16100,8000,0),800,color='Stone')
path('WrongAlley',(16100,8000,0),(16100,9200,0),600,color='Stone')
path('LoopAlley',(16100,9200,0),(18000,9200,0),600,color='Stone');path('LoopHome',(18000,9200,0),(19200,8000,0),600,color='Stone')
path('AlleyToRoof',(16100,8000,0),(15500,6500,0),700,color='Stone');path('RoofApproach',(15500,6500,0),(15500,5500,0),700,color='Stone')
node('WrongWay',(16100,9000,0),text='这里的旧集市路已封闭，但巷道可回到中央广场。记住桥的位置，继续寻找屋顶入口。')
node('RouteIntel',(15500,6500,0),text='现实的拱桥已断，记忆中的屋顶仍相连。橙色屋顶通向 M6；现实高露台可以看见水渠封印 N3。沿水渠寻找旧药铺，别被新门牌误导。')
roof=[(15500,4900,180),(16400,4900,360),(17300,4900,540),(17300,4100,720),(16100,3900,950)]
for i,p in enumerate(roof):floor('Roof_'+str(i),p,(800,800),'Platform')
floor('M3_RoofTop',(16100,4200,950),(1100,1000),'Platform');cp(3,(16100,4200,950),1,True)
node('M6',(16100,4400,950),1,'MIRROR',(2500,4800,1000),0,0)
floor('M4_CanalInner',(22400,8000,300),(2400,1800));cp(5,(22400,8000,300),1)
node('M7Return',(22600,8000,300),1,'MIRROR',(8500,7400,100),0,90)
node('CloudGate',(22400,8500,300),1,'MIRROR',(29700,8000,1400),1,0,True)
floor('F1_Archive',(22000,4200,2200),(3400,2200),'Gold');cp(8,(22000,4200,2200),1)
node('ArchiveReturn',(23200,4200,2200),1,'MIRROR',(8000,4600,2200),0,0)
node('EvidenceL1',(21700,4000,2200),text='旧桥资料 / 旅店材料：镇中心旧街的入口位于旧桥西岸；旧集市在东岸，不能从集市直达旧街。桥西有沿水渠延伸的小路。')
node('EvidenceL2',(22300,4000,2200),text='阁楼投递记录：信件投递到桥西旧药铺。旧药铺临水渠，位于通往镇中心的小路上；新门牌对应的是东岸新店，并非信件目的地。')
node('ArchiveMap',(22000,4600,2200),text='旧地图：蓝线是南北水渠，横跨水面的灰线是旧桥。\nWEST：旧桥西岸 → 临渠旧药铺 → 镇中心。\nEAST：旧桥东岸 → 新药铺 → 集市。\nMARKET：跨桥 → 东岸集市 → 封闭货场。\n对照旧桥资料和投递记录，走到对应道路牌按 E 选择，再用 Q 激活那条路的紫色锚点。')
for id,p in [('ChoiceWest',(21000,4300,2200)),('ChoiceEast',(23000,4300,2200)),('ChoiceMarket',(22000,3500,2200))]:node(id,p)
target('FinalWest',(21000,4700,2460));target('FinalEast',(23000,4700,2460));target('FinalMarket',(22000,3200,2460))
# Readable spatial model: river / bridge / west apothecary / east market.
floor('MapTable',(22000,5000,2250),(1300,650),'Stone')
box('MapRiver',(22000,5000,2280),(90,600,15),'Mirror',collision=False)
box('MapBridge',(22000,5000,2300),(900,80,40),'Stone',collision=False)
box('MapOldShop',(21600,4800,2340),(140,140,100),'Gold',collision=False)
box('MapNewShop',(22400,4800,2340),(140,140,100),'Mist',collision=False)
sign('WEST: OLD SHOP | CANAL | EAST: NEW SHOP',(21400,5100,2500),1,size=25)
node('M9',(22600,3800,2200),1,'MIRROR',(22300,1700,2000),1,0)
floor('MF_FinalCourt',(22300,1700,2000),(1700,1300),'Gold')
node('M10',(22800,1700,2000),1,'MIRROR',(8300,1800,2000),0,0)

# Cloud is still Memory. Every reconfigurable branch has a permanent root.
floor('C0_Entry',(29700,8000,1400),(1100,1100),'Cloud');cp(5,(29700,8000,1400),1,True)
node('CloudReturn',(29400,8000,1400),1,'MIRROR',(22400,8200,300),1,-90)
path('CloudEntryStairs',(29700,8000,1400),(31500,8000,1800),650,color='Cloud')
floor('C1_StableRoot',(32000,8000,1800),(1000,1000),'Cloud');target('StairA',(32000,8350,2050))
path('StairA_East',(32400,8000,1800),(34600,8000,2400),650,color='Platform',group=1,orientation=0)
path('StairA_North',(32000,8400,1800),(32000,9750,2100),650,color='Platform',group=1,orientation=1)
floor('SupplyStable',(32000,10200,2100),(1100,900),'Cloud')
for i,(x,y,z) in enumerate([(32000,9650,2380),(32000,10100,2400)]):
    a=sub.spawn_actor_from_class(u.WML2CloudPiece,v((x,y,z)));a.set_actor_label('L3_Recharge'+str(i));a.set_folder_path('L3/Cloud/Supply');a.get_editor_property('mesh').set_static_mesh(sphere);a.get_editor_property('mesh').set_material(0,mat['Charge']);a.set_actor_scale3d(u.Vector(2,2,2))
    for k,val in dict(id=u.Name('L3_Recharge'+str(i)),kind=u.L2CloudKind.RECHARGE,size=u.Vector(850,900,850),motion=u.Vector(200,0,0),period=4.0,world_filter=1,sets_flag=u.Name('L3_Recharge'+str(i))).items():a.set_editor_property(k,val)
floor('C2_StableRoot',(35000,8000,2400),(1000,1000),'Cloud');cp(6,(35000,8000,2400),1,True);target('StairB',(35000,8350,2650))
path('StairB_Up',(35000,7600,2400),(35000,6350,2900),650,color='Platform',group=2,orientation=0)
path('StairB_Across',(35400,8000,2400),(37600,8000,2500),650,color='Platform',group=2,orientation=1)
floor('AnchorA_Stable',(35000,5800,2900),(1100,1100),'Cloud');target('AnchorA',(35000,5500,3150))
floor('AnchorB_Stable',(38000,8000,2500),(1100,1100),'Cloud');target('AnchorB',(38000,8300,2750))
path('AnchorA_Permanent',(35000,5800,2900),(38000,5000,2800),650,color='Spring',flag='L3_AnchorAActive')
path('AnchorB_Permanent',(38000,8000,2500),(38000,5600,2800),650,color='Spring',flag='L3_AnchorBActive')
floor('C3_M8Stable',(38000,5000,2800),(1200,1200),'Cloud');cp(7,(38000,5000,2800),1,True)
node('M8',(38000,4800,2800),1,'MIRROR',(8000,4600,2200),0,0)
node('Shortcut',(38300,5200,2800),1,'MIRROR',(29700,8000,1400),1,0,True)
node('ShortcutBack',(29700,8200,1400),1,'MIRROR',(38000,5000,2800),1,-90,True)
# Optional timed stepping stones; stable roots never disappear.
floor('TimedCloud1',(33000,10200,2100),(600,600),'Cloud',timed=True)
floor('TimedCloud2',(33800,10200,2100),(600,600),'Cloud',timed=True)
floor('TimedReturnStable',(34600,10200,2100),(850,850),'Cloud')
node('TimedReturn',(34600,10200,2100),1,'MIRROR',(32000,10200,2100),1,180,True)
for i in range(24):
    x=28000+(i%8)*1900;y=4000+(i//8)*4000
    box('DistantCloud_'+str(i),(x,y,650),(1000,600,180),'Mist',1,collision=False)
for name,p,w in [('R0 OLD STREET',(1200,8600,300),0),('R1 FOUNTAIN',(4700,9000,350),0),('R2 TERRACE / N3',(1800,5400,1350),0),('R3 CANAL SEALS',(7600,8800,500),0),('R4 UPPER DECK',(7400,5200,2550),0),('M1 MEMORY HUB',(18500,8700,350),1),('M2 MIRROR ALLEYS',(14900,7400,400),1),('M3 ROOFTOPS',(15700,4600,1350),1),('M4 CANAL INNER',(21600,8700,650),1),('F1 ARCHIVE',(21200,5200,2700),1),('C0 CLOUD ENTRY',(29000,8700,1800),1),('C1 STAIR A: EAST / NORTH',(31100,8650,2300),1),('C2 STAIR B: UP / ACROSS',(34200,8700,2950),1),('C3 ANCHORS / M8',(37200,5550,3250),1)]:sign(name,p,w,size=45)

# Actual movement route, not position teleports. Transfers use the normal mirrors.
step((1700,8000,0));use((4900,8000,0),'FountainLever');step((5200,8000,0));use((5500,8000,0),'M5')
use((19400,8000,0),'M5Return');use((5500,8000,0),'M5')
step((16100,8000,0));use((16100,9000,0),'WrongWay');step((16100,9200,0));step((18000,9200,0));step((19200,8000,0));step((16100,8000,0));use((15500,6500,0),'RouteIntel');step((15500,5500,0))
for i,p in enumerate(roof):step(p,'dash' if i==4 else 'jump')
step((16100,4200,950));step((16100,4200,950),'fall');use((16100,4400,950),'M6');step((2500,4800,1000),'pulse','N3')
for p in [(4000,5400,750),(5500,6200,450),(7000,7000,100),(8500,7400,100)]:step(p)
use((8500,7700,100),'M7','reject');step((8600,7600,100),'pulse','N1');step((8000,7400,100));step((8000,8200,350),'jump',second=.4);step((8000,8200,350),'pulse','N2');step((8500,7400,100),'glide');step((8500,7400,100),'assert','L3_M7Unlocked');use((8500,7700,100),'M7')
use((22600,8000,300),'M7Return');use((8500,7700,100),'M7');use((22400,8500,300),'CloudGate')
step((32000,8000,1800));step((32000,8000,1800),'pulse','StairA');step((32000,9700,2045));step((32000,10200,2100),'jump');step((33000,10200,2100),'jump');step((33800,10200,2100),'jump');step((34600,10200,2100),'jump');use((34600,10200,2100),'TimedReturn');step((32000,9700,2045));step((32000,8000,1800));step((32000,8000,1800),'pulse','StairA')
step((35000,8000,2400));step((35000,5800,2900));step((35000,5800,2900),'pulse','AnchorA');step((35000,8000,2400));step((35000,8000,2400),'pulse','StairB');step((38000,8000,2500));step((38000,8000,2500),'pulse','AnchorB');step((38000,5000,2800));step((38000,5000,2800),'fall');use((38300,5200,2800),'Shortcut');use((29700,8200,1400),'ShortcutBack');use((38000,4800,2800),'M8')
use((7700,4600,2200),'M8b');use((29700,8200,1400),'ShortcutBack');use((38000,4800,2800),'M8');use((8300,4600,2200),'M8c')
use((22600,3800,2200),'M9','reject');use((21700,4000,2200),'EvidenceL1');use((22300,4000,2200),'EvidenceL2');use((22000,4600,2200),'ArchiveMap');use((23000,4300,2200),'ChoiceEast','reject');use((22000,3500,2200),'ChoiceMarket','reject');use((21000,4300,2200),'ChoiceWest');step((21000,4300,2200),'pulse','FinalWest');step((21000,4300,2200),'assert','L3_M9Active');use((22600,3800,2200),'M9');use((22800,1700,2000),'M10');step((8700,1800,2000))
d.set_editor_property('route',route)
ls.save_current_level()
out=Path(u.Paths.project_saved_dir())/'WaterMirrorBuild';out.mkdir(parents=True,exist_ok=True)
(out/'L3_MANIFEST.json').write_text(json.dumps({'actors':manifest,'steps':len(route)},indent=2),encoding='utf-8')
print('L3_BUILD_OK actors='+str(len(manifest))+' route='+str(len(route)))

# Reapply replaceable architecture/prop placeholders after rebuilding gameplay.
exec(compile((Path(u.Paths.project_dir())/'Scripts/dress_l3_maze.py').read_text(encoding='utf-8-sig'),'dress_l3_maze.py','exec'),{})
