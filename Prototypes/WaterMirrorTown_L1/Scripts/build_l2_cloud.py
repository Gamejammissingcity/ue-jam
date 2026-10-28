"""Deterministic L2-only authoring. Back up L2 before running. UE 5.8.4."""
import unreal as u
import json
import random
rng=random.Random(20261028)
from pathlib import Path
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for a in sub.get_all_level_actors():
    if isinstance(a,(u.StaticMeshActor,u.TextRenderActor,u.WMNode,u.WMDirector,u.PlayerStart,u.WML2CloudPiece,u.WML2CloudDirector)):sub.destroy_actor(a)
    elif isinstance(a,u.DirectionalLight):a.set_actor_rotation(u.Rotator(pitch=-45,yaw=-30,roll=0),False)
    elif isinstance(a,u.PostProcessVolume):
        settings=a.get_editor_property('settings')
        for k,val in dict(override_auto_exposure_bias=True,auto_exposure_bias=-14,override_motion_blur_amount=True,motion_blur_amount=0,override_bloom_intensity=True,bloom_intensity=.15).items():settings.set_editor_property(k,val)
        a.set_editor_property('settings',settings)
root='/Game/WaterMirrorTown/L2Cloud'
assets=u.AssetToolsHelpers.get_asset_tools();parent=u.load_asset('/Game/LevelPrototyping/Materials/M_FlatCol')
colors={'Stone':(.43,.46,.5),'Platform':(1,.44,.09),'Cloud':(.57,.82,1),'Mirror':(.08,.32,1),'Target':(.7,.16,.95),'Spring':(.17,.9,.34),'Charge':(.1,1,.85),'Gold':(1,.8,.18),'Mist':(.7,.78,.9)}
mats={}
for name,c in colors.items():
    path=root+'/Materials/MI_'+name
    m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else assets.create_asset('MI_'+name,root+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    u.MaterialEditingLibrary.set_material_instance_parent(m,parent)
    for param in u.MaterialEditingLibrary.get_vector_parameter_names(parent):u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m,param,u.LinearColor(*c,1))
    u.EditorAssetLibrary.save_loaded_asset(m);mats[name]=m
cube=u.load_asset('/Engine/BasicShapes/Cube');sphere=u.load_asset('/Engine/BasicShapes/Sphere');cylinder=u.load_asset('/Engine/BasicShapes/Cylinder')
def v(p):return u.Vector(*p)
def box(name,pos,size,color='Stone',tags=(),collision=True,shape=None):
    a=sub.spawn_actor_from_class(u.StaticMeshActor,v(pos));a.set_actor_label(name);c=a.static_mesh_component;c.set_static_mesh(shape or cube);c.set_material(0,mats[color]);a.set_actor_scale3d(v([x/100 for x in size]));c.set_mobility(u.ComponentMobility.MOVABLE if 'WaterLevel' in tags else u.ComponentMobility.STATIC)
    c.set_collision_profile_name('BlockAll' if collision else 'NoCollision');a.set_actor_enable_collision(collision);a.set_editor_property('tags',[u.Name(t) for t in tags]+([] if collision else [u.Name('NoCollision')]));a.set_folder_path('L2/Courtyard');return a
WORLD_SIGN_TEXT={'医生 / Doctor': 'Doctor', '井水拉杆': 'Well Lever', 'M3 / 旧井水镜': 'M3 / Well Mirror', '云端裂隙 [E]': 'Cloud Rift [E]', '旧井说明': 'Well Guide', '返回现实庭院': 'Return to Courtyard', '投递记录': 'Delivery Record', '完成关卡 / 旧街入口': 'Exit / Old Street', '回现实解开封印': 'Return to Reality', '解除封印 / 读取碑文': 'Release Seal / Read Runes', '返回云端 CP5': 'Return to Cloud CP5', '折叠水镜：阁楼方向': 'Fold Mirror / To Attic'}
def label(text,pos,yaw=180):
    a=sub.spawn_actor_from_class(u.TextRenderActor,v(pos),u.Rotator(pitch=0,yaw=yaw,roll=0));a.text_render.set_text(WORLD_SIGN_TEXT.get(text,text));a.text_render.set_world_size(32);a.text_render.set_text_render_color(u.Color(235,245,255,255));a.set_actor_label('Sign_'+text);a.set_folder_path('L2/Signs');return a
def node(id,kind,pos,name='',world=-1,requires='',safe=None,text=''):
    a=sub.spawn_actor_from_class(u.WMNode,v(pos));a.set_actor_label(id)
    for k,value in dict(id=u.Name(id),kind=getattr(u.WMKind,kind),display_name=name or id,world_filter=world,requires_flag=u.Name(requires),safe_point=v(safe or pos),text=text).items():a.set_editor_property(k,value)
    a.set_folder_path('L2/Quest')
    color='Mirror' if kind in ('MIRROR','RETURN') or id in ('CloudEntry','CloudFold') else 'Gold'
    box('Visual_'+id,(pos[0],pos[1],pos[2]-85),(120,120,8),color,() if world<0 else ('Reality' if world==0 else 'Memory',),False,cylinder)
    label(name or id,(pos[0],pos[1],pos[2]+130),-90)
    return a
manifest=[]
def piece(id,kind,pos,size=(500,500,60),color='Platform',world=1,flag='',sets='',index=0,duration=12,delay=0,motion=(0,160,0)):
    if kind=='TIMED':pos=(pos[0]+rng.choice([-55,0,55]),pos[1]+rng.choice([-35,0,35]),pos[2])
    if kind=='SPRING':pos=(pos[0]+rng.choice([-45,45]),pos[1],pos[2])
    a=sub.spawn_actor_from_class(u.WML2CloudPiece,v(pos));a.set_actor_label(id);c=a.get_editor_property('mesh');c.set_static_mesh(sphere if kind in ('TARGET','RECHARGE','DECORATION') else cube);c.set_material(0,mats[color]);a.set_actor_scale3d(v([x/100 for x in size]));c.set_collision_profile_name('BlockAll')
    for k,value in dict(id=u.Name(id),kind=getattr(u.L2CloudKind,kind),size=v(size),world_filter=world,requires_flag=u.Name(flag),sets_flag=u.Name(sets),index=index,duration=duration,delay=delay,motion=v(motion)).items():a.set_editor_property(k,value)
    if kind=='RECHARGE':a.set_actor_scale3d(u.Vector(1.8,1.8,1.8))  # Visual orb only; Size retains the generous recharge volume.
    a.set_editor_property('period',rng.uniform(3.4,4.8));a.set_folder_path('L2/Cloud/'+kind.title());manifest.append(dict(id=id,kind=kind,position=pos,size=size));return a
def platform(id,x,y,top,size=500,kind='PLATFORM',color='Platform',**kw):return piece(id,kind,(x,y,top-30),(size,size,60),color,**kw)
def cp(n,x,y,top):
    platform('CP'+str(n),x,y,top,650,'CHECKPOINT','Charge',sets='bL2CP'+str(n),index=n)
    label('CP'+str(n)+' / SAFE',(x,y+220,top+200))
def target(id,pos,flag='',index=0,world=1):return piece(id,'TARGET',pos,(100,100,100),'Target',sets=flag,index=index,world=world)
def pawn(x,y,z):return (x,y,z+90)
route=[]
def step(pos,action='',target='',second=.34,dash=.65):
    s=u.L2CloudTestStep()
    for k,value in dict(position=v(pos),action=action,target=u.Name(target),second_jump=second,dash_at=dash).items():s.set_editor_property(k,value)
    route.append(s)

# A/B: the original sketch's courtyard, NW well and eastern pharmacy remain legible.
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',u.WMGameMode)
d=sub.spawn_actor_from_class(u.WMDirector,u.Vector());d.set_editor_property('chapter',2);d.set_editor_property('standalone_preview',True);d.set_editor_property('spawn_point',v((-650,-1450,90)));d.set_actor_label('L2_Quest')
cloud=sub.spawn_actor_from_class(u.WML2CloudDirector,u.Vector());cloud.set_actor_label('L2_CloudAbilitiesAndMechanisms');cloud.set_editor_property('dash_speed',2100)
sub.spawn_actor_from_class(u.PlayerStart,v((-650,-1450,90)),u.Rotator(pitch=0,yaw=90,roll=0))
box('Courtyard',(-650,0,-50),(2600,3500,100));box('Pharmacy',(1400,0,300),(500,1800,600));box('AtticFloor',(500,750,510),(650,650,60),'Gold')
box('AtticWall',(1050,1250,800),(100,750,600));label('APOTHECARY / ATTIC',(500,1000,780),-90)
for x in (-2000,1900):box('GardenBoundary',(x,0,150),(80,3600,300))
for y in (-1800,1800):box('GardenBoundary',(-50,y,150),(3900,80,300))
box('WellBase',(-1200,850,-30),(400,400,30))
for dx,dy,sx,sy in [(0,185,400,30),(0,-185,400,30),(-185,0,30,340),(185,0,30,340)]:box('WellRim',(-1200+dx,850+dy,35),(sx,sy,70))
box('WellWater',(-1200,850,-20),(340,340,10),'Mirror',('WaterLevel',),False)
node('Doctor','NPC',(-750,-850,90),'医生 / Doctor',0)
box('DoctorBody',(-750,-850,95),(70,70,190),'Gold',('Reality',),False)
gate=node('GateL2','LEVER',(-650,550,90),'井水拉杆',0,'bL2Started');gate.set_editor_property('sets_flag',u.Name('bL2WaterRaised'))
node('M3','MIRROR',(-1200,560,90),'M3 / 旧井水镜',requires='bL2MirrorActive',safe=(-1200,450,90))
node('CloudEntry','READABLE',(500,-1300,90),'云端裂隙 [E]',1,'bL2EnteredMemory',pawn(4000,-1400,2200))
node('WellNote','READABLE',(-1550,650,90),'旧井说明',text='先与医生交谈，开闸蓄水；再用 M3 进入记忆，前往庭院南侧蓝色裂隙。')
node('ReturnL2','RETURN',(750,750,630),'返回现实庭院',1,'bL2ClueCollected',(-650,-1100,90))
node('Clue','CLUE',(430,750,630),'投递记录',1,'bL2CP6',text='旧信件投递记录\n收件地址：桥西旧药铺。\n日期：迁址前最后一个春日。\n\n记忆中的新门牌与纸上的旧址并不相同。你记下记录，准备回去告诉医生。')
exit=node('ExitL2','EXIT',(-1450,-1450,90),'完成关卡 / 旧街入口',0);exit.set_editor_property('extent',v((190,190,140)))
box('ExitMarker',(-1450,-1450,4),(350,350,8),'Target',collision=False)

# Stage 1: two-jump rise and a forgiving short glide.
cp(1,4000,-1400,2200)
platform('DoubleJumpLesson',4500,-1400,2440,500);platform('GlideLesson',5200,-1400,2440,600)
label('SPACE x2 > HOLD SPACE > SHIFT',(4200,-1100,2700))
# Stage 2: two long gaps, then staggered short recovery platforms.
for x,y in [(7500,-1400),(9800,-1400)]:platform('DashLanding_'+str(x),x,y,2440,500)
platform('DashRecoveryCloud',10400,-1250,2440,500,'TIMED','Cloud',flag='bL2DashSeal',duration=30)
target('ClearDashSeal',(5250,-1150,2620),'bL2DashSeal')
piece('DashSeal','BARRIER',(5570,-1400,2650),(80,650,500),'Target',flag='bL2DashSeal')
cp(2,11000,-1400,2440)
# Stage 3: four ordered, temporary stepping clouds (repeat mechanic later near attic).
target('TimerA',(11100,-1120,2620),'CloudTimerA')
for i in range(4):platform('TimedA'+str(i+1),11000,-800+i*600,2440,420,'TIMED','Cloud',flag='CloudTimerA',duration=12,delay=i*.45)
cp(3,11000,1600,2440)
label('Q > 4 CLOUDS / 12 SECONDS',(11300,-1300,2800),-90)
# Stage 4: two long glide legs, four moving charge volumes.
platform('GlideRest',13400,1600,2240,650)
for j,(x,z) in enumerate([(11800,2590),(12600,2500),(14200,2390),(15000,2300)]):
    piece('Charge'+str(j+1),'RECHARGE',(x,1600,z),(450,800,950),'Charge',sets='bL2Charge'+str(j+1),motion=(0,180 if j%2==0 else -180,0))
cp(4,15800,1600,2040)
label('HOLD SPACE / CYAN RESTORES DASH',(11300,1250,2780))
# Stage 5: seeded combinations: two springs land on temporary clouds.
timed_spring_landings=set(rng.sample([0,1,2],2))
for i in range(4):
    sy=1900+i*800;top=2040+i*350
    platform('Spring'+str(i+1),15800,sy,top,360,'SPRING','Spring',flag='bL2SpringUnlock'+str(i+1),sets='bL2SpringUsed'+str(i+1),duration=8 if i==0 else 0)
    piece('SpringBinding'+str(i+1),'BARRIER',(15800,sy,top+75),(370,35,150),'Target',flag='bL2SpringUnlock'+str(i+1))
    target('SpringTarget'+str(i+1),(16000,sy-200,top+180),'bL2SpringUnlock'+str(i+1))
    if i in timed_spring_landings:platform('SpringLanding'+str(i+1),15800,sy+500,top+350,650,'TIMED','Cloud',flag='bL2SpringUnlock'+str(i+1),duration=12)
    else:platform('SpringLanding'+str(i+1),15800,sy+500,top+350,650)
    label('Q > GREEN SPRING '+str(i+1),(15500,sy,top+200),-90)
cp(5,15800,5200,3440)
# Stage 6: reality clue/lever and two passes of the three-symbol sequence.
node('CloudMidReturn','MIRROR',pawn(15800,5350,3440),'回现实解开封印',1,'bL2CP5',(-1100,100,90))
node('RealitySeal','READABLE',(-1100,-100,90),'解除封印 / 读取碑文',0,'bL2ReturnedToRealityMidway')
node('CloudMidReenter','MIRROR',(-850,100,90),'返回云端 CP5',0,'bL2RealitySeal',pawn(15800,5200,3440))
for i,(x,text) in enumerate([(15450,'1 FLOWER'),(15800,'2 MOON'),(16150,'3 WATER')]):
    target('Rune'+str(i+1),(x,5620,3650),index=i+1)
    label(text,(x,5620,3800),-90)
piece('PuzzleBarrier','BARRIER',(15800,5750,3650),(1100,100,500),'Target',flag='bL2PuzzleSolved')
platform('RuneBridge',15800,5800,3440,650,flag='bL2PuzzleSolved')
node('CloudFold','READABLE',pawn(15800,5800,3440),'折叠水镜：阁楼方向',1,'bL2PuzzleSolved',pawn(3000,750,1600))
# Stage 7: four descending timed clouds physically approach the original attic.
cp(6,3000,750,1600)
target('TimerB',(3000,1000,1780),'CloudTimerB')
for i,(x,z) in enumerate([(2500,1400),(2000,1200),(1500,1000),(1000,800)]):platform('TimedB'+str(i+1),x,750,z,400,'TIMED','Cloud',flag='CloudTimerB',duration=12,delay=i*.35)
label('GOLD ATTIC <',(2800,500,1900),0)
box('CloudSea',(10000,2000,400),(70000,70000,20),'Mist',('Memory',),False)
fog=next((a for a in sub.get_all_level_actors() if isinstance(a,u.ExponentialHeightFog)),None)
if not fog:fog=sub.spawn_actor_from_class(u.ExponentialHeightFog,v((10000,2000,1000)))
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_editor_property('fog_density',.015);fc.set_editor_property('fog_height_falloff',.1);fc.set_editor_property('start_distance',2500)
# Repeating silhouettes and low cloud masses imply depth without a generated world.
for i in range(28):
    x=3500+(i%7)*1900;y=-3300+(i//7)*3000
    piece('DistantCloud'+str(i),'DECORATION',(x,y,1100+(i%3)*100),(1400,1000,180),'Mist')
for i in range(12):platform('DistantEcho'+str(i),3000+i*1400,8500+(i%3)*700,2500+(i%4)*160,260,'DECORATION','Cloud')

# Physical test route. Only authored water mirrors/portals teleport the player.
step((-650,-1450,90),'negative_exit');step((-650,-1100,90),'use','Doctor');step((-650,350,90),'use','GateL2');step((-650,350,90),'wait','bL2MirrorActive');step((-1200,450,90),'use','M3');step((-900,-1450,90));step((500,-1450,90),'use','CloudEntry')
step(pawn(4000,-1400,2200),'assert','bL2CP1');step(pawn(4000,-1400,2200),'fall')
step(pawn(4500,-1400,2440),'jump');step(pawn(5200,-1400,2440),'glide');step(pawn(5200,-1400,2440),'pulse','ClearDashSeal')
step(pawn(5400,-1400,2440));step(pawn(7500,-1400,2440),'dash');step(pawn(7700,-1400,2440));step(pawn(9800,-1400,2440),'dash');step(pawn(10400,-1250,2440),'jump');step(pawn(11000,-1400,2440),'jump');step(pawn(11000,-1400,2440),'assert','bL2CP2')
step(pawn(11000,-1400,2440),'pulse','TimerA');step(pawn(11000,-1400,2440),'expired','CloudTimerA');step(pawn(11000,-1400,2440),'pulse','TimerA')
for i in range(4):step(pawn(11000,-800+i*600,2440),'dash' if i==1 else 'jump',dash=.1)
step(pawn(11000,1600,2440),'jump');step(pawn(11000,1600,2440),'assert','bL2CP3')
step(pawn(11200,1600,2440));step(pawn(13400,1600,2240),'glide');step(pawn(13600,1600,2240));step(pawn(15800,1600,2040),'glide');step(pawn(15800,1600,2040),'assert','bL2CP4')
for i in range(4):
    sy=1900+i*800;top=2040+i*350
    step(pawn(15800,sy-300,top),'pulse','SpringTarget'+str(i+1));step(pawn(15800,sy+500,top+350),'spring')
step(pawn(15800,5200,3440),'jump');step(pawn(15800,5200,3440),'assert','bL2CP5');step(pawn(15800,5200,3440),'use','CloudMidReturn');step((-1100,100,90),'assert','bL2ReturnedToRealityMidway');step((-1100,100,90),'use','RealitySeal');step((-850,100,90),'use','CloudMidReenter');step(pawn(15800,5200,3440),'assert','bL2ReenteredMemory')
step(pawn(15800,5200,3440),'wrong_rune','Rune3')
for i in (2,1,3,2,1,3):step(pawn(15800,5200,3440),'pulse','Rune'+str(i))
step(pawn(15800,5200,3440),'assert','bL2PuzzleSolved');step(pawn(15800,5800,3440),'jump');step(pawn(15800,5800,3440),'use','CloudFold');step(pawn(3000,750,1600),'assert','bL2CP6');step(pawn(3000,750,1600),'pulse','TimerB')
for x,z in [(2500,1400),(2000,1200),(1500,1000),(1000,800)]:step(pawn(x,750,z),'jump')
step((500,750,630),'jump');step((500,750,630),'use','Clue');step((500,750,630),'clue_repeat');step((700,750,630),'use','ReturnL2');step((-650,-1100,90),'negative_exit');step((-650,-1100,90),'use','Doctor');step((-1400,-1100,90));step((-1450,-1450,90))
# Deliberate failure tests are skipped only by the separate clean timing run.
expanded=[]
for i,s in enumerate(route):
    expanded.append(s)
    if s.get_editor_property('action')=='assert' and str(s.get_editor_property('target')) in ['bL2CP'+str(n) for n in range(2,7)]:
        t=u.L2CloudTestStep();t.set_editor_property('position',s.get_editor_property('position'));t.set_editor_property('action','fall');expanded.append(t)
    if s.get_editor_property('action')=='pulse' and str(s.get_editor_property('target'))=='TimerB':
        for action in ('expired','pulse'):
            t=u.L2CloudTestStep();t.set_editor_property('position',s.get_editor_property('position'));t.set_editor_property('action',action);t.set_editor_property('target',u.Name('CloudTimerB' if action=='expired' else 'TimerB'));expanded.append(t)
cloud.set_editor_property('route',expanded)
assert ls.save_current_level()
Path(u.Paths.project_saved_dir(),'WaterMirrorBuild','L2_CLOUD_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('L2_CLOUD_MAP_SAVED',len(manifest),'pieces',len(route),'test steps')
