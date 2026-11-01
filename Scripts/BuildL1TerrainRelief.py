import unreal,math,random,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1TerrainRelief') for a in actors),'Already built'
f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest()
def sig(a):
 c=a.get_component_by_class(unreal.StaticMeshComponent);return [str(a.get_actor_transform()),str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]
protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
mats={k:unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/'+v) for k,v in {'grass':'M_Shore_Grass','meadow':'M_OuterMeadow','stone':'M_Shore_Stone','soil':'M_Shore_Soil','leaves':'M_Shore_Leaves'}.items()};random.seed(402);made=[]
def add(name,loc,scale,mat,yaw=0):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc),unreal.Rotator(yaw=yaw));a.set_actor_label('TerrainRelief_'+name);a.set_folder_path('L1_ArtTest/10_TerrainRelief/'+mat);c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'));c.set_material(0,mats[mat]);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('L1TerrainRelief'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
# Broad, low background rises; wholly outside original playable banks and visual river corridor.
for side in [-1,1]:
 for i in range(8):
  x=side*random.uniform(5100,8500);y=-5800+i*1650+random.uniform(-220,220)
  add('MeadowRise%d_%d'%(side,i),(x,y,-230),(random.uniform(18,26),random.uniform(15,23),random.uniform(6,10)),'meadow',random.uniform(-40,40))
 # Interrupt the straight east/west outer edge with overlapping irregular lobes.
 for i in range(12):
  add('OuterEdge%d_%d'%(side,i),(side*10400,-6500+i*1150,-180),(random.uniform(14,21),random.uniform(13,19),random.uniform(4.5,7)),'meadow',random.uniform(-30,30))
 for i in range(7):
  x=side*random.uniform(4300,8000);y=random.uniform(-6500,6500)
  add('RockOutcrop%d_%d'%(side,i),(x,y,random.uniform(30,90)),(random.uniform(2,4),random.uniform(2,4),random.uniform(2,4)),'stone',random.uniform(0,180))
# Shallow irregular soil/grass transitions at the rear of the inn, away from interactions.
for i,(x,y) in enumerate([(1750,1930),(1980,1910),(2220,1940)]):
 add('InnSoil'+str(i),(x,y,-20),(3.6,1.9,.44),'soil',i*17)
 add('InnShrub'+str(i),(x,y+80,30),(1.3,1.1,.9),'leaves',i*23)
# Break the hard northern/southern edges without covering the river bend.
for side in [-1,1]:
 for i,x in enumerate([-2800,-1600,-400,800,2000]):
  add('EndEdge%d_%d'%(side,i),(x,side*8350,-200),(random.uniform(13,18),random.uniform(12,17),random.uniform(4.5,6.5)),'meadow',i*19)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made)
assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/TerrainRelief';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(new_visuals=len(made),protected_actors=len(protected),formal_unchanged=True,placeholder_geometry=True,no_new_collision=True),indent=2),encoding='utf-8')
