import unreal,random,json,hashlib
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('NaturalBoundary') for a in actors),'Already built'
formal=root/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(formal.read_bytes()).hexdigest()
def signature(a):
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 return [str(a.get_actor_transform()),str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]
protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
hidden=[]
for a in actors:
 if a.actor_has_tag('GrayboxFallbackVisual') and any(a.actor_has_tag('CollisionOwner_StaticMeshActor_'+str(i)) for i in range(3,7)):
  a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False,False);a.set_actor_hidden_in_game(True);hidden.append(a.get_name())
assert len(hidden)==4
mats={k:unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_'+k) for k in ['Grass','Leaves','LeavesLight','Stone','Bark']};assert all(mats.values())
random.seed(48);made=[]
def add(name,shape,x,y,z,scale,mat):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,z),unreal.Rotator(yaw=random.uniform(-30,30)));a.set_actor_label('NaturalBoundary_'+name);a.set_folder_path('L1_ArtTest/06_NaturalBoundary/'+mat)
 c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/'+shape));c.set_material(0,mats[mat]);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name(t) for t in ['NaturalBoundary','VisualOnly','NoCollision']];made.append(a)
# All boundary dressing stays outside the original playable rectangle.
points=[]
for side in [-1,1]:
 for y in range(-2100,2200,600):points.append((side*3500,y+random.uniform(-130,130),'x'))
 for x in range(-2800,2900,650):points.append((x+random.uniform(-130,130),side*2700,'y'))
for i,(x,y,axis) in enumerate(points):
 rise=random.uniform(100,240)
 scale=(7,10,rise/50+2) if axis=='x' else (10,7,rise/50+2)
 add('Slope'+str(i),'Sphere',x,y,-80,scale,'Grass')
 add('Rock'+str(i),'Sphere',x,y,rise*.3,(random.uniform(2,4),random.uniform(2,4),random.uniform(2,4)),'Stone')
 if i%3!=1:
  height=random.uniform(450,750)
  add('Trunk'+str(i),'Cylinder',x,y,height/2,(.65,.65,height/100),'Bark')
  add('Crown'+str(i),'Sphere',x,y,height,(4.5,4,3.8),'Leaves' if i%2 else 'LeavesLight')
 for j in range(2):add('Shrub%d_%d'%(i,j),'Sphere',x+random.uniform(-150,150),y+random.uniform(-150,150),70,(2.4,2.1,1.8),'Leaves')
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made)
assert e.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==h
out=root/'SourceArt/L1/TGJ_L1_20261031/NaturalBoundary';out.mkdir(exist_ok=True)
(out/'report.json').write_text(json.dumps(dict(hidden_wall_visuals=hidden,new_visuals=len(made),protected_actors=len(protected),formal_unchanged=True,placeholder_geometry=True),indent=2),encoding='utf-8')
unreal.log('NATURAL_BOUNDARY_OK')
