"""Run with UE's PythonScript commandlet after compiling WaterMirrorTownEditor.
Only authors /Game/WaterMirrorTown. Existing template assets are never changed.
X points right/east on the reference sketches, Y points up/north. Units: cm.
"""
import unreal as u
import json, pathlib

ROOT='/Game/WaterMirrorTown'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
assets=u.AssetToolsHelpers.get_asset_tools()
cube=u.load_asset('/Engine/BasicShapes/Cube')
cylinder=u.load_asset('/Engine/BasicShapes/Cylinder')
parent=u.load_asset('/Game/LevelPrototyping/Materials/M_FlatCol')
params=u.MaterialEditingLibrary.get_vector_parameter_names(parent)
u.log('WM material parameters: '+str(params))
colors={'Ground':(.23,.26,.29),'Path':(.13,.5,.24),'Block':(.55,.1,.08),'Interact':(.95,.65,.06),'Mirror':(.05,.4,.85),'Jump':(.95,.35,.06),'Checkpoint':(.05,.85,.8),'Exit':(.6,.12,.85),'Building':(.33,.35,.38),'Water':(.04,.2,.35)}
mats={}
for name,c in colors.items():
    path=ROOT+'/Materials/MI_'+name
    m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else assets.create_asset('MI_'+name,ROOT+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    u.MaterialEditingLibrary.set_material_instance_parent(m,parent)
    for p in params:u.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m,p,u.LinearColor(*c,1))
    u.EditorAssetLibrary.save_loaded_asset(m)
    mats[name]=m

manifest={}
def v(t):return u.Vector(*t)
def box(name,pos,size,color='Building',tags=(),shape=None,collision=True):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,v(pos))
    a.set_actor_label(name)
    c=a.static_mesh_component;c.set_static_mesh(shape or cube)
    c.set_material(0,mats[color]);c.set_mobility(u.ComponentMobility.MOVABLE if any(t in tags for t in ['Boat','Wheel','Gate','WaterLevel']) else u.ComponentMobility.STATIC)
    a.set_actor_scale3d(v(tuple(s/100 for s in size)))
    a.set_editor_property('tags',[u.Name(t) for t in tags]+([] if collision else [u.Name('NoCollision')]))
    if not collision:
        c.set_collision_profile_name('NoCollision')
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        a.set_actor_enable_collision(False)
    a.set_folder_path('Graybox/'+(tags[0] if tags else 'Common'))
    return a
def label(text,pos):
    a=actors.spawn_actor_from_class(u.TextRenderActor,v(pos),u.Rotator(0,-90,0));a.set_actor_label('Label_'+text)
    a.text_render.set_text(text);a.text_render.set_world_size(32);a.text_render.set_text_render_color(u.Color(240,240,220,255))
    a.set_folder_path('DebugLabels')
def node(id,kind,pos,name='',text='',world=-1,requires='',sets='',safe=None,extent=(140,140,140),marker=True):
    n=actors.spawn_actor_from_class(u.WMNode,v(pos));n.set_actor_label(id)
    for k,value in dict(id=u.Name(id),kind=getattr(u.WMKind,kind),display_name=name or id,text=text,world_filter=world,requires_flag=u.Name(requires),sets_flag=u.Name(sets),extent=v(extent),safe_point=v(safe or pos)).items():n.set_editor_property(k,value)
    n.set_folder_path('Gameplay')
    if marker:
        color='Mirror' if kind in ['MIRROR','RETURN'] else 'Exit' if kind=='EXIT' else 'Checkpoint' if kind=='CHECKPOINT' else 'Interact'
        h=18 if kind in ['MIRROR','RETURN','CHECKPOINT','EXIT'] else 100
        tags=[] if world<0 else ['Reality' if world==0 else 'Memory']
        box('Visual_'+id,(pos[0],pos[1],pos[2]-88+h/2),(120,120,h),color,tags, cylinder if kind in ['MIRROR','RETURN'] else None,False)
        label(id,(pos[0],pos[1],pos[2]+85))
    return n
def step(pos,action='',id='',flag='',jump=False):
    s=u.WMTestStep();s.set_editor_property('position',v(pos));s.set_editor_property('action',action);s.set_editor_property('node',u.Name(id));s.set_editor_property('expected_flag',u.Name(flag));s.set_editor_property('jump',jump);return s
def base(chapter,name,spawn):
    path=ROOT+f'/Levels/L{chapter}/'+name
    if u.EditorAssetLibrary.does_asset_exist(path):
        raise RuntimeError('Refusing to overwrite existing map '+path+'; archive it explicitly before rebuilding.')
    levels.new_level(path)
    w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    w.get_world_settings().set_editor_property('default_game_mode',u.WMGameMode)
    d=actors.spawn_actor_from_class(u.WMDirector,u.Vector());d.set_actor_label('QuestDirector_L'+str(chapter));d.set_editor_property('chapter',chapter);d.set_editor_property('spawn_point',v(spawn))
    p=actors.spawn_actor_from_class(u.PlayerStart,v(spawn),u.Rotator(pitch=0,yaw=-90 if chapter==1 else 90,roll=0));p.set_actor_label('PlayerStart_L'+str(chapter))
    sun=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,2500),u.Rotator(-45,-35,0));sun.light_component.set_editor_property('intensity',80000);sun.light_component.set_editor_property('atmosphere_sun_light',True)
    actors.spawn_actor_from_class(u.SkyAtmosphere,u.Vector())
    sky=actors.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,1800));sky.light_component.set_editor_property('real_time_capture',True)
    pp=actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_editor_property('unbound',True)
    settings=pp.get_editor_property('settings');settings.set_editor_property('override_auto_exposure_min_brightness',True);settings.set_editor_property('override_auto_exposure_max_brightness',True);settings.set_editor_property('auto_exposure_min_brightness',12);settings.set_editor_property('auto_exposure_max_brightness',12);settings.set_editor_property('override_auto_exposure_bias',True);settings.set_editor_property('auto_exposure_bias',0);pp.set_editor_property('settings',settings)
    manifest[name]={'spawn':spawn,'reference_page':4-chapter,'path':path}
    return d
def save(d,route):
    d.set_editor_property('test_route',route)
    if not levels.save_current_level():raise RuntimeError('Map save failed')

# L1: right bank spawn/inn; central river; left-bank M2 and south-west exit.
d=base(1,'L1_BrokenBridge',(2350,1700,90))
box('EastBank',(1700,0,-50),(2600,4400,100),'Ground')
box('WestBank',(-1700,0,-50),(2600,4400,100),'Ground')
box('River',(0,0,-140),(800,4600,30),'Water',collision=False)
for x in [-3100,3100]:box('Boundary',(x,0,400),(100,4600,800))
for y in [-2250,2250]:box('Boundary',(0,y,400),(6200,100,800))
box('Inn',(1650,1500,240),(1000,700,480))
box('InnDoor',(2180,1500,130),(30,180,260),'Path',collision=False)
box('BridgeEastStub',(850,600,-25),(900,360,50),'Path')
box('BridgeWestStub',(-850,600,-25),(900,360,50),'Path')
box('MemoryBridge',(0,600,-25),(800,360,50),'Path',['Memory'])
for y in [365,835]:box('DockRail',(450,y,200),(1650,90,400))
box('MooredBoat',(500,600,170),(360,390,340),'Block',['Memory','Boat'])
box('BoatCabin',(500,600,360),(240,240,80),'Block',['Memory','Boat'])
box('WaterChannel',(1250,-800,-15),(250,1100,30),'Water',collision=False)
box('SluiceGate',(1250,-300,100),(250,70,200),'Interact',['Memory','Gate'])
wheel=box('WaterWheel',(1450,-600,180),(250,70,250),'Interact',['Memory','Wheel'],cylinder)
wheel.set_actor_rotation(u.Rotator(90,0,0),False)
box('FlowFeedback',(1250,-800,5),(140,1000,10),'Mirror',['Memory','Flow'],collision=False)
node('Owner','NPC',(2350,1350,90),'与旅店老板交谈',world=0)
node('BridgeNote','READABLE',(1250,1050,90),'检查断桥','桥面中央断裂。岸边的水仍映出完整的旧桥。')
node('BoatNote','READABLE',(1000,600,90),'查看小船','小船搁浅在渡口窄道。沿水渠去水车旁打开闸门。',world=1)
node('M1','MIRROR',(1700,-150,90),safe=(1850,-150,90))
node('GateL1','LEVER',(1650,-1150,90),'开启水闸',world=1,sets='bL1GateOpened')
node('FarBank','FAR_BANK',(-1100,600,90),world=1,requires='bL1BridgePathOpen',sets='bL1ReachedFarBank',extent=(300,250,130),marker=False)
node('M2','MIRROR',(-1450,-450,90),requires='bL1ReachedFarBank',safe=(-1650,-450,90))
node('ExitL1','EXIT',(-2350,-1800,90),'前往花药铺',extent=(220,220,150))
r=[step((2350,1700,90),'negative_exit'),step((2350,1500,90),'use','Owner'),step((2350,1000,90)),step((1900,200,90)),step((1850,-150,90),'use','M1'),step((1850,-150,90),'assert',flag='bL1EnteredMemory'),step((1850,-1000,90),'use','GateL1'),step((1850,-1000,90),'wait',flag='bL1BoatMoved'),step((1850,-1000,90),'use','GateL1'),step((1850,600,90)),step((1100,600,90)),step((0,600,90)),step((-1100,600,90),'assert',flag='bL1ReachedFarBank'),step((-1650,600,90)),step((-1650,-450,90),'use','M2'),step((-1650,-450,90),'assert',flag='bL1Returned'),step((-2350,-450,90)),step((-2350,-1800,90))]
save(d,r)

# L2: well to north-west, doctor south-west, pharmacy and attic to east.
d=base(2,'L2_Apothecary',(-650,-1450,90))
box('Courtyard',(-800,0,-50),(2100,3400,100),'Ground')
box('JumpLaunch',(500,-1350,-50),(900,400,100),'Path')
box('PharmacyBackWall',(1400,100,500),(160,2400,1000))
box('PharmacyNorthWall',(900,1150,500),(1000,100,1000))
box('PharmacyWestGuard',(230,100,500),(90,2350,1000))
for x in [-1900,1550]:box('Boundary',(x,0,500),(100,3500,1000))
for y in [-1750,1750]:box('Boundary',(-150,y,500),(3500,100,1000))
box('WellRim',(-1200,850,35),(320,320,70),'Building',shape=cylinder)
box('WellWater',(-1200,850,42),(240,240,10),'Mirror',['WaterLevel'],cylinder,False)
node('Doctor','NPC',(-750,-850,90),'与医生交谈',world=0)
node('WellNote','READABLE',(-1000,800,90),'查看旧井','水位太低，无法看清倒影。井旁的拉杆可以引水。')
node('GateL2','LEVER',(-650,550,90),'打开井边水闸',requires='bL2Started',sets='bL2WaterRaised')
node('M3','MIRROR',(-1100,450,90),requires='bL2MirrorActive',safe=(-900,350,90))
platforms=[]
for i,name in enumerate(['WoodenCrate','FlowerStand','Awning','Balcony','Eaves','Attic']):
    y=-1000+i*350;top=90*(i+1);platforms.append((500,y,top+90))
    box(name,(500,y,top-35),(250,250,70),'Checkpoint' if i==2 else 'Jump',['Memory'])
    label(name,(500,y,top+160))
box('AtticFloor',(830,750,505),(420,320,70),'Jump',['Memory'])
node('JumpL2','JUMP_ZONE',(700,-150,500),world=1,extent=(500,1450,750),marker=False)
node('CheckpointL2','CHECKPOINT',platforms[2],world=1,sets='bL2CheckpointReached',safe=platforms[2],extent=(120,120,115))
node('FallL2','FALL',(750,50,-100),world=1,extent=(500,1250,180),marker=False)
node('Clue','CLUE',(500,780,630),'阅读旧信件投递记录','旧信件投递记录\n收件地点：桥西旧药铺。\n备注：门牌迁移前，信件仍投递至旧址。\n\n这与医生记忆中的现址不同。你把内容记入线索日志。',world=1)
node('ReturnL2','RETURN',(900,750,630),'返回现实庭院',world=1,requires='bL2ClueCollected',safe=(-650,-1100,90))
node('ExitL2','EXIT',(-1450,-1450,90),'前往记忆迷径',extent=(180,180,130))
r=[step((-650,-1100,90),'use','Doctor'),step((-650,350,90),'use','GateL2'),step((-650,350,90),'wait',flag='bL2MirrorActive'),step((-900,350,90),'use','M3'),step((-900,-1350,90)),step((500,-1350,90))]
for i,p in enumerate(platforms):
    r.append(step(p,jump=True))
    if i==2:r.extend([step(p,'assert',flag='bL2CheckpointReached'),step(p,'fall')])
r += [step((500,750,630),'use','Clue'),step((500,750,630),'clue_repeat'),step((800,750,630),'use','ReturnL2'),step((-650,-1100,90),'assert',flag='bL2Returned'),step((-650,-1050,90),'use','Doctor'),step((-1400,-1050,90)),step((-1450,-1450,90))]
save(d,r)

# L3: one branch, west dead-end, north-east roof jumps, south-east market exit.
d=base(3,'L3_MemoryMaze',(1300,350,90))
box('EntryStreet',(1300,1600,-50),(600,3000,100),'Ground')
box('NorthStreet',(1900,3000,-50),(2600,600,100),'Ground')
box('DeadEnd',(650,2500,-50),(800,450,100),'Ground')
box('WestBuilding',(500,1600,500),(950,1200,1000))
box('DeadEndBack',(200,2500,500),(100,550,1000))
box('WestNorthBuilding',(500,2850,500),(800,150,1000))
box('CentralBuilding',(2450,1500,600),(1600,2300,1200))
box('SouthBuilding',(2400,250,500),(1600,150,1000))
box('NorthBoundary',(2200,3375,500),(4500,150,1000))
box('WestBoundary',(940,1600,500),(100,1400,1000))
box('ArchLeft',(1010,1500,300),(100,220,600))
box('ArchRight',(1590,1500,300),(100,220,600))
box('ArchLintel',(1300,1500,550),(600,220,100),'Path',['Memory'])
box('CollapsedArch',(1300,1500,220),(500,240,440),'Block',['Reality'])
box('Fountain',(1300,600,30),(240,240,60),'Building',shape=cylinder)
box('FountainWater',(1300,600,40),(180,180,10),'Mirror',['WaterLevel'],cylinder,False)
node('GateL3','LEVER',(1050,500,90),'开启喷泉水闸',sets='bL3WaterRaised')
node('M5','MIRROR',(1450,700,90),requires='bL3Mirror1Active',safe=(1300,950,90))
node('Sign','READABLE',(1300,2600,90),'阅读旧街路牌','镇中心：向右，沿屋顶的橙色标记前进。\n向左：旧巷尽头，可原路返回。')
node('RouteL3','ROUTE',(2000,3000,90),world=1,requires='bL3EnteredMemory',sets='bL3RouteFound',extent=(250,250,150),marker=False)
ps=[]
for i in range(4):
    x=2950+i*350;top=(i+1)*90;ps.append((x,3000,top+90))
    box('RoofPlatform'+str(i+1),(x,3000,top-35),(250,320,70),'Checkpoint' if i==1 else 'Jump',['Memory'])
box('RoofLanding',(4000,2650,325),(400,400,70),'Path')
for i in range(9):box('DescentStep'+str(i),(4000,2400-i*90,320-i*40-20),(400,100,40),'Path')
box('ExitCourtyard',(4000,800,-50),(600,1700,100),'Ground')
for x in [3650,4350]:box('CourtyardBoundary',(x,1000,550),(100,2400,1100))
box('OldMarket',(4000,350,230),(600,240,460),'Block',['Memory'])
node('JumpL3','JUMP_ZONE',(3300,2950,500),world=1,requires='bL3RouteFound',extent=(1100,380,700),marker=False)
node('CheckpointL3','CHECKPOINT',ps[1],world=1,sets='bL3CheckpointReached',safe=ps[1],extent=(120,130,115))
node('JumpDone','FINISH_JUMP',(4000,2650,450),world=1,requires='bL3RouteFound',sets='bL3JumpCompleted',extent=(180,180,120),marker=False)
node('M6','MIRROR',(4000,1000,90),requires='bL3JumpCompleted',safe=(4000,800,90))
node('ExitL3','EXIT',(4000,100,90),'抵达镇中心',extent=(220,150,140))
r=[step((1150,350,90),'use','GateL3'),step((1150,350,90),'wait',flag='bL3Mirror1Active'),step((1550,350,90)),step((1550,950,90),'use','M5'),step((1300,2500,90)),step((550,2500,90)),step((1300,2500,90)),step((1300,3000,90)),step((2000,3000,90),'assert',flag='bL3RouteFound'),step((2600,3000,90))]
for i,p in enumerate(ps):
    r.append(step(p,jump=True))
    if i==1:r.extend([step(p,'assert',flag='bL3CheckpointReached'),step(p,'fall')])
r += [step((4000,2650,450),'assert',flag='bL3JumpCompleted'),step((4000,1700,90)),step((4000,1200,90),'use','M6'),step((4000,800,90),'assert',flag='bL3ReturnedToReality'),step((4000,100,90))]
save(d,r)
u.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
pathlib.Path(u.Paths.project_saved_dir(),'WaterMirrorBuild','map-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('WM_BUILD_MAPS_COMPLETE')
