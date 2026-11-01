import unreal,json,hashlib,math
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1Sightlines') for a in actors),'Already arranged'
def signature(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z]
protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode) or isinstance(a,unreal.PlayerStart)}
f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();changes=[]
# Open windows in the outer tree line opposite key standing positions.
for a in actors:
 label=a.get_actor_label();v=a.get_actor_location()
 if label.startswith('NaturalBoundary_Crown'):
  if (v.x < -2800 and -900<v.y<1200) or (v.x>2800 and -1200<v.y<1400):
   a.set_actor_scale3d(unreal.Vector(2.8,2.6,3.5));changes.append(label)
# Group the outer backdrop trees at the edges of key view cones.
for i in range(36):
 group=i//6;j=i%6;centers=[(-6500,-4200),(-7200,2800),(-2500,6500),(3800,6500),(7500,2600),(6500,-5000)];cx,cy=centers[group];x=cx+(j%3-1)*420;y=cy+(j//3-.5)*550;height=700+(i%4)*100
 for kind in ['Trunk','Crown']:
  a=next(a for a in actors if a.get_actor_label()=='Background_Forest'+kind+str(i));a.set_actor_location(unreal.Vector(x,y,height/2-50 if kind=='Trunk' else height-50),False,False);changes.append(a.get_actor_label())
# Low contrast ground patches suggest the existing route without covering interactive markers.
soil=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Soil');made=[]
for i,(x,y,sx,sy,yaw) in enumerate([(2180,1100,2.3,4,-35),(1840,850,2.3,4,-45),(1470,700,2.3,3,-60),(-1450,180,2.2,3.4,0),(-1780,-800,2.2,3.5,-25)]):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,-2),unreal.Rotator(yaw=yaw));a.set_actor_label('Sightline_PathPatch'+str(i));a.set_folder_path('L1_ArtTest/12_Sightlines/Ground');c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'));c.set_material(0,soil);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(sx,sy,.06));a.tags=[unreal.Name('L1Sightlines'),unreal.Name('NoCollision'),unreal.Name('VisualOnly')];made.append(a)
for name,loc in [('Inn',(2100,1450,240)),('Gate',(1650,-1100,240)),('Exit',(-2350,-1700,220))]:
 a=s.spawn_actor_from_class(unreal.PointLight,unreal.Vector(*loc));a.set_actor_label('Sightline_Accent_'+name);a.set_folder_path('L1_ArtTest/12_Sightlines/Accents');c=a.get_component_by_class(unreal.PointLightComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS);c.set_intensity(650);c.set_attenuation_radius(550);c.set_light_color(unreal.LinearColor(1,.78,.49,1));c.set_cast_shadows(False);a.tags=[unreal.Name('L1Sightlines')];made.append(a)
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/Sightlines';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(adjusted_visuals=len(changes),new_actors=len(made),protected_actors=len(protected),formal_unchanged=True,views=[dict(name='spawn',location=[2350,1700,165],yaw=-90),dict(name='gate',location=[1800,-1000,165],yaw=145),dict(name='far-bank',location=[-1100,600,165],yaw=-125)]),indent=2),encoding='utf-8')
