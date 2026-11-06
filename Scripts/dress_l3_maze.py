"""Additive, repeatable L3 art placeholders. Does not rebuild or move gameplay actors.
Run in the editor after build_l3_maze.py, or independently. Units: centimetres.
All dressing ignores collision/interaction traces; gameplay retains original proxies.
"""
import unreal as u
import math, json
from pathlib import Path

sub=u.get_editor_subsystem(u.EditorActorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert '/L3/L3_MemoryMaze' in u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()
assert not any(a.actor_has_tag('L3_ReusableArt') for a in sub.get_all_level_actors()), 'L3 reusable art exists: restore the explicit pre-art backup before regenerating placeholders.'
TAG='L3_SetDress'
for a in list(sub.get_all_level_actors()):
    if a.actor_has_tag(TAG): sub.destroy_actor(a)
meshes={n:u.load_asset('/Engine/BasicShapes/'+n) for n in ['Cube','Cylinder','Sphere','Cone']}
mats={n:u.load_asset('/Game/WaterMirrorTown/L2Cloud/Materials/MI_'+n) for n in ['Stone','Platform','Cloud','Mirror','Target','Spring','Charge','Gold','Mist']}
assert all(meshes.values()) and all(mats.values())
parts=[]; coverage={}; buildings=[]

def part(name,p,s,color='Stone',world=1,shape='Cube',rotation=(0,0,0),category='Architecture'):
    a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p),u.Rotator(pitch=rotation[0],yaw=rotation[1],roll=rotation[2]))
    a.set_actor_label('L3Art_'+name)
    a.set_folder_path('L3/Art/'+category)
    a.set_editor_property('tags',[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if world==0 else 'Memory')])
    c=a.static_mesh_component;c.set_static_mesh(meshes[shape]);c.set_material(0,mats[color]);c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(u.Vector(*(q/100 for q in s)))
    parts.append({'name':name,'category':category,'position':p,'size':s,'world':world})
    return a

def house(name,x,y,z,w=700,d=650,h=900,world=1,detail=True):
    buildings.append(name)
    part(name+'_Plinth',(x,y,z+25),(w+90,d+90,50),world=world)
    part(name+'_Body',(x,y,z+h/2),(w,d,h),'Stone',world)
    part(name+'_Belt',(x,y,z+h*.55),(w+30,d+30,35),'Mist',world)
    # Two pitched roof slabs, overhanging eaves and ridge: town silhouette.
    for side in [-1,1]:
        part(name+'_Roof'+str(side),(x+side*w*.26,y,z+h+90),(w*.62,d+120,60),'Mist',world,rotation=(-side*25,0,0))
    part(name+'_Ridge',(x,y,z+h+190),(50,d+150,55),'Stone',world)
    if detail:
        for side in [-1,1]:
            for ix in [-.28,.28]:
                part(name+'_Window'+str(side)+str(ix),(x+w*ix,y+side*(d/2+3),z+h*.65),(110,15,160),'Mirror',world)
        part(name+'_Door',(x,y-d/2-5,z+140),(150,18,280),'Mist',world)
        part(name+'_Awning',(x,y-d/2-100,z+320),(w*.65,230,35),'Cloud',world,rotation=(0,0,8))

def portal(id,p,world):
    x,y,z=p; cat='Mirrors/'+id
    part(id+'_Basin',(x,y,z+12),(240,240,24),'Stone',world,'Cylinder',category=cat)
    part(id+'_Water',(x,y,z+26),(200,200,12),'Mirror',world,'Cylinder',category=cat)
    for side in [-1,1]:
        part(id+'_Pillar'+str(side),(x+side*135,y,z+165),(35,60,330),'Stone',world,category=cat)
        part(id+'_Rune'+str(side),(x+side*135,y-34,z+220),(22,8,60),'Mirror',world,category=cat)
    part(id+'_Lintel',(x,y,z+335),(325,85,45),'Stone',world,category=cat)
    part(id+'_Crest',(x,y,z+385),(70,70,70),'Mirror',world,'Sphere',category=cat)
    # Water remains a low pool: no opaque sheet in front of the player.

# Reality old streets, canal district, elevated terraces and distant town blocks.
for i,x in enumerate([900,1800,2700,3600]):
    for side,y in enumerate([6570,9530]):house('R_OldStreet_'+str(i)+'_'+str(side),x,y,-60,740,650,760+(i%3)*160,0)
for i,x in enumerate([4700,5700,6700]):house('R_FountainBackdrop_'+str(i),x,10150,-80,820,700,1050+(i%2)*180,0)
for i,(x,y,h) in enumerate([(9900,7400,1000),(9900,8500,1300),(7100,9400,800),(8500,9600,1000)]):house('R_Canal_'+str(i),x,y,0,700,700,h,0)
house('R_TerraceHouse',2000,3750,0,1150,700,1700,0)
house('R_UpperDeckTower',9250,4650,0,600,900,3000,0)
for i,x in enumerate([7100,8300,9500]):house('R_FinalStreet_'+str(i),x,650,0,950,800,2700,0)
# Narrow canal visible alongside, not replacing the walkable court or return route.
part('R_CanalWater',(10500,6500,-20),(650,7800,25),'Mirror',0)
for x in [10140,10860]:part('R_CanalBank'+str(x),(x,6500,10),(75,7900,160),'Stone',0)
for i in range(7):house('R_Skyline_'+str(i),900+i*1500,12000,-100,1100,1000,1200+(i%3)*400,0,False)
# Low city foundations and water make gaps read as canals, not empty space.
for prefix,x,w in [('R',5600,0),('M',19300,1)]:
    part(prefix+'_TownFoundation',(x,7000,-650),(11400,13000,600),'Stone',w)
    part(prefix+'_LowerCanal',(x,7000,-325),(11700,13300,20),'Mirror',w)
    for i,px in enumerate([x-4500,x-2800,x+200,x+2200,x+4200]):
        part(prefix+'_LowerQuay'+str(i),(px,7000,-260),(700,11000,110),'Stone',w)
# The old fountain has a raised coping, central stem and two stepped bowls.
for dx,dy,sx,sy in [(-350,0,60,760),(350,0,60,760),(0,-350,700,60),(0,350,700,60)]:
    part('Fountain_Coping'+str(dx)+str(dy),(5400+dx,8500+dy,120),(sx,sy,100),'Stone',0,category='Mechanisms/Fountain')
part('Fountain_Stem',(5400,8500,245),(90,90,300),'Stone',0,'Cylinder',category='Mechanisms/Fountain')
for z,sz in [(220,300),(400,200)]:part('Fountain_Bowl'+str(z),(5400,8500,z),(sz,sz,45),'Cloud',0,'Cylinder',category='Mechanisms/Fountain')
part('Fountain_Finial',(5400,8500,470),(80,80,100),'Gold',0,'Sphere',category='Mechanisms/Fountain')

# Memory alleys: buildings on BOTH sides of the route and readable roof supports.
for i,(x,y,w,d,h) in enumerate([(14800,7400,650,900,1000),(17200,7100,1100,900,1000),(16950,8500,800,350,850),(15000,9300,800,700,1150),(17000,10200,1100,700,900),(18800,10300,1100,800,1300),(19900,6600,950,800,1200),(20800,8000,600,1000,950),(18400,6600,1000,800,1100)]):
    house('M_AlleyHouse_'+str(i),x,y,-60,w,d,h)
for i,(x,y,z) in enumerate([(15500,4900,180),(16400,4900,360),(17300,4900,540),(17300,4100,720),(16100,3900,950)]):
    part('M_RoofBuilding_'+str(i),(x,y,z-650),(720,720,1200),'Stone')
    part('M_RoofCornice_'+str(i),(x,y,z-65),(850,850,45),'Mist')
    for dx in [-220,220]:part('M_RoofWindow_'+str(i)+'_'+str(dx),(x+dx,y-365,z-350),(100,15,160),'Mirror')
for i,x in enumerate([21400,22500,23700]):house('M_CanalShop_'+str(i),x,9650,100,850,800,1000+(i%2)*300)
part('M_CanalWater',(24400,7000,40),(600,6500,25),'Mirror')
for i in range(6):house('M_Background_'+str(i),14500+i*1800,12000,-100,1200,900,1200+(i%3)*450,detail=False)
for i,(x,y,z,w) in enumerate([(1600,8600,0,0),(3100,8400,0,0),(4700,8800,0,0),(8900,8500,100,0),(19000,8600,0,1),(16200,9500,0,1),(22200,8600,300,1)]):
    cat='StreetFurniture'
    part('LanternPost'+str(i),(x,y,z+220),(25,25,440),'Stone',w,category=cat)
    part('LanternBox'+str(i),(x,y,z+440),(100,100,130),'Gold',w,category=cat)
    part('LanternRoof'+str(i),(x,y,z+530),(150,150,60),'Stone',w,'Cone',category=cat)
    part('BenchSeat'+str(i),(x+180,y,z+55),(240,90,25),'Stone',w,category=cat)
    part('BenchBack'+str(i),(x+180,y+45,z+110),(240,20,100),'Mist',w,category=cat)
    for dx in [100,260]:part('BenchLeg'+str(i)+'_'+str(dx),(x+dx,y,z+25),(25,75,50),'Stone',w,category=cat)

# Archive: open-front reading room, perimeter walls, side entrance gaps, beams,
# clerestory roof strips, bookcases, evidence desks, map-table base and final gate.
cat='Archive'
part('Archive_BackWall',(22000,5280,2550),(3400,60,700),category=cat)
for x in [20330,23670]:
    part('Archive_SideNorth'+str(x),(x,4870,2550),(60,760,700),category=cat)
    part('Archive_SideSouth'+str(x),(x,3310,2550),(60,420,700),category=cat)
for x in [20370,21500,22500,23630]:
    part('Archive_Column'+str(x),(x,3150,2600),(100,100,800),category=cat)
    part('Archive_Rafter'+str(x),(x,4200,3010),(65,2200,70),'Mist',category=cat)
part('Archive_EntryLintel',(22000,3150,3020),(3400,140,120),'Stone',category=cat)
for x in [20450,23550]:part('Archive_RoofStrip'+str(x),(x,4200,3080),(380,2400,90),'Stone',category=cat)
for x in [20700,21300,22900,23500]:
    part('Archive_Bookcase'+str(x),(x,5160,2470),(420,160,540),'Mist',category=cat)
    for row in range(3):
        part('Shelf'+str(x)+'_'+str(row),(x,5060,2280+row*160),(430,210,20),'Stone',category=cat)
        for col in range(5):part('Book'+str(x)+'_'+str(row)+'_'+str(col),(x-160+col*80,5045,2350+row*160),(48,110,110),'Cloud' if col%2 else 'Gold',category=cat)
for x in [21520,22480]:
    part('ReadingBench'+str(x),(x,3680,2240),(340,100,80),'Stone',category=cat)
for x in [21550,22450]:part('MapTableLeg'+str(x),(x,5000,2225),(60,400,70),'Stone',category=cat)
house('M_FinalCourt_Backdrop',22300,500,700,1600,700,2000)

# Complete visual proxy for every interaction actor, without moving its focus.
nodes=[a for a in sub.get_all_level_actors() if isinstance(a,u.WML3Point)]
for a in nodes:
    id=str(a.get_editor_property('id'));loc=a.get_actor_location();x,y,z=loc.x,loc.y,loc.z-90
    world=a.get_editor_property('world_filter');kind=a.get_editor_property('kind')
    before=len(parts);cat='Interactions/'+id
    if kind==u.WMKind.MIRROR:portal(id,(x,y,z),world)
    elif kind==u.WMKind.CHECKPOINT:
        for dx in [-100,100]:
            for dy in [-100,100]:part(id+'_Corner'+str(dx)+str(dy),(x+dx,y+dy,z+8),(45,45,16),'Gold',world,category=cat)
    elif id=='FountainLever':
        part('Lever_Pedestal',(x,y+120,z+55),(100,80,110),'Stone',world,category=cat)
        part('Lever_Pivot',(x,y+120,z+130),(65,65,65),'Gold',world,'Sphere',category=cat)
        part('Lever_Handle',(x,y+95,z+180),(18,18,140),'Gold',world,rotation=(25,0,0),category=cat)
        part('Lever_Grip',(x,y+65,z+240),(100,30,30),'Mist',world,category=cat)
        part('Fountain_Pipe',(x+150,y+120,z+30),(250,40,40),'Stone',world,category=cat)
    elif id.startswith('Evidence'):
        part(id+'_Desk',(x,y+140,z+92),(240,150,20),'Stone',world,category=cat)
        for dx in [-90,90]:part(id+'_Leg'+str(dx),(x+dx,y+140,z+43),(25,120,86),'Stone',world,category=cat)
        for n in range(3):part(id+'_Paper'+str(n),(x+n*12,y+130,z+108+n*6),(100,70,5),'Gold' if n==2 else 'Cloud',world,rotation=(0,n*9,0),category=cat)
        part(id+'_Seal',(x+25,y+130,z+128),(24,24,8),'Target',world,'Cylinder',category=cat)
    elif id=='ArchiveMap':
        part('ArchiveMap_Lectern',(x,y+160,z+80),(150,90,160),'Stone',world,category=cat)
        part('ArchiveMap_Paper',(x,y+160,z+170),(230,140,16),'Gold',world,rotation=(0,0,15),category=cat)
        part('ArchiveMap_CanalDiagram',(x,y+160,z+185),(20,130,5),'Mirror',world,category=cat)
    elif id.startswith('Choice') or id in ['WrongWay','RouteIntel','TerraceGuide']:
        part(id+'_Post',(x,y+160,z+100),(24,24,200),'Stone',world,category=cat)
        part(id+'_Board',(x,y+160,z+200),(230,25,75),'Gold',world,category=cat)
        part(id+'_Arrow',(x+120,y+145,z+200),(55,25,55),'Gold',world,rotation=(0,0,45),category=cat)
    else:
        part(id+'_Obelisk',(x,y+170,z+100),(100,100,200),'Gold',world,category=cat)
        part(id+'_Crown',(x,y+170,z+230),(150,150,70),'Cloud',world,'Cone',category=cat)
    coverage[id]={'kind':str(kind),'parts':len(parts)-before}

# Pulse targets get mounting sockets, rune fins and a ring-like cradle. The purple
# original remains the ONLY raycast target and keeps all existing state feedback.
for a in list(sub.get_all_level_actors()):
    if not isinstance(a,u.WML3Block) or not a.get_editor_property('target'):continue
    id=str(a.get_editor_property('id'));p=a.get_actor_location();w=a.get_editor_property('world_filter');cat='Mechanisms/'+id
    part(id+'_Socket',(p.x,p.y,p.z-110),(150,150,70),'Stone',w,'Cylinder',category=cat)
    for dx in [-100,100]:part(id+'_RuneFin'+str(dx),(p.x+dx,p.y,p.z),(25,80,190),'Mist',w,category=cat)
    part(id+'_Crossbar',(p.x,p.y+70,p.z+110),(230,35,30),'Target',w,category=cat)
    coverage[id]={'kind':'PulseTarget','parts':4}

# Give floating labels a tangible signboard and support, including area names.
for a in list(sub.get_all_level_actors()):
    if not isinstance(a,u.TextRenderActor) or not a.get_actor_label().startswith('L3_Sign_'):continue
    text=str(a.text_render.get_editor_property('text'));p=a.get_actor_location();size=a.text_render.get_editor_property('world_size')
    width=max(100,len(text)*size*.56);world=0 if a.actor_has_tag('Reality') else 1
    # TextRender's horizontal axis is local -Y, hence world -X at yaw -90.
    part('SignBoard_'+a.get_name(),(p.x-width/2,p.y+16,p.z+size*.38),(width+35,20,size*1.5),'Cloud',world,category='Signage')
    part('SignPost_'+a.get_name(),(p.x-width/2,p.y+22,p.z-95),(16,16,190),'Mist',world,category='Signage')

# Cloud machinery roots and recharge devices are recognizable suspended relics.
for id,x,y,z in [('A',32000,8000,1800),('B',35000,8000,2400)]:
    part('Stair'+id+'_Bearing',(x,y,z-100),(620,620,140),'Stone',shape='Cylinder',category='CloudMechanisms')
    for dx in [-360,360]:part('Stair'+id+'_GearHub'+str(dx),(x+dx,y,z-40),(140,140,100),'Mist',shape='Cylinder',category='CloudMechanisms')
for a in sub.get_all_level_actors():
    if not isinstance(a,u.WML2CloudPiece):continue
    # Station pedestal stays at its track centre; original moving cyan orb is intact.
    p=a.get_actor_location();name=a.get_actor_label()
    part(name+'_Cradle',(p.x,p.y,p.z-190),(300,300,80),'Stone',shape='Cylinder',category='CloudMechanisms')
    for dx in [-200,200]:part(name+'_TrackEnd'+str(dx),(p.x+dx,p.y,p.z-130),(35,80,180),'Charge',category='CloudMechanisms')
    coverage[name]={'kind':'Recharge','parts':3}
for i,(x,y,z) in enumerate([(29000,6000,300),(31000,12000,700),(34500,11900,900),(39000,9500,1200)]):
    house('Cloud_TownEcho_'+str(i),x,y,z,750,750,900+(i%2)*400,detail=False)

assert all(v['parts']>0 for v in coverage.values())
assert ls.save_current_level()
out=Path(u.Paths.project_saved_dir())/'WaterMirrorBuild'
out.mkdir(parents=True,exist_ok=True)
(out/'L3_SETDRESS_MANIFEST.json').write_text(json.dumps({'parts':parts,'buildings':buildings,'interaction_coverage':coverage,'collision':'All added art has NoCollision; original gameplay geometry retained.'},indent=2),encoding='utf-8')
print('L3_SETDRESS_OK parts='+str(len(parts))+' buildings='+str(len(buildings))+' interactions='+str(len(coverage)))
