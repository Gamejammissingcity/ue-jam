import unreal,json,hashlib,random,math
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1Background') for a in actors),'Background already exists'
formal=root/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(formal.read_bytes()).hexdigest()
protected={a.get_name():str(a.get_actor_transform()) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
mats={k:unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_'+k) for k in ['Grass','Leaves','Stone','Bark']}
made=[];random.seed(62)
def add(name,shape,loc,scale,mat):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc));a.set_actor_label('Background_'+name);a.set_folder_path('L1_ArtTest/07_Background/'+mat)
 c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/'+shape));c.set_material(0,mats[mat]);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('L1Background'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
# Four overlapping outer strips leave the playable river and ground untouched.
for name,loc,scale in [('East',(6800,0,-150),(75,140,2)),('West',(-6800,0,-150),(75,140,2)),('North',(0,5700,-150),(65,70,2)),('South',(0,-5700,-150),(65,70,2))]:add('Ground'+name,'Cube',loc,scale,'Grass')
for i in range(36):
 angle=i*math.tau/36;x=math.cos(angle)*random.uniform(5800,8000);y=math.sin(angle)*random.uniform(4800,6800);height=random.uniform(650,1150)
 add('ForestTrunk'+str(i),'Cylinder',(x,y,height/2-50),(.9,.9,height/100),'Bark')
 add('ForestCrown'+str(i),'Sphere',(x,y,height-50),(6,5,6),'Leaves')
for i in range(16):
 angle=i*math.tau/16;x=math.cos(angle)*14500;y=math.sin(angle)*12500
 add('Ridge'+str(i),'Sphere',(x,y,-500),(random.uniform(45,65),random.uniform(35,55),random.uniform(35,60)),'Stone')
# Atmospheric sky needs no saved project setting changes.
if not any(isinstance(a,unreal.SkyAtmosphere) for a in actors):
 a=s.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0));a.set_actor_label('Background_SkyAtmosphere');a.set_folder_path('L1_ArtTest/07_Background/Sky');a.tags=[unreal.Name('L1Background')]
for a in actors:
 if isinstance(a,unreal.DirectionalLight):
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_editor_property('atmosphere_sun_light',True)
assert all(str(a.get_actor_transform())==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert e.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==h
out=root/'SourceArt/L1/TGJ_L1_20261031/Background';out.mkdir(exist_ok=True)
(out/'report.json').write_text(json.dumps(dict(background_meshes=len(made),formal_unchanged=True,protected_actors=len(protected),placeholder_geometry=True),indent=2),encoding='utf-8')
unreal.log('L1_BACKGROUND_OK')
