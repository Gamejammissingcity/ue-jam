import unreal,json,math,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1RiverExtension') for a in actors),'Already extended'
f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();protected={a.get_name():str(a.get_actor_transform()) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
river=next(a for a in actors if a.get_actor_label()=='River');water=river.get_component_by_class(unreal.StaticMeshComponent).get_material(0)
soil=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_OuterMeadow');grass=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Grass');leaves=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Leaves');bark=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Bark')
hidden=[]
for a in actors:
 label=a.get_actor_label();v=a.get_actor_location()
 if label in ('Background_GroundNorth','Background_GroundSouth') or (label.startswith('NaturalBoundary_') and abs(v.x)<1250 and abs(v.y)>2200):
  c=a.get_component_by_class(unreal.StaticMeshComponent)
  if c:c.set_visibility(False,False);a.set_actor_hidden_in_game(True);hidden.append(label)
made=[]
def add(name,loc,scale,mat,shape='Cube',yaw=0):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc),unreal.Rotator(yaw=yaw));a.set_actor_label('RiverExtension_'+name);a.set_folder_path('L1_ArtTest/09_RiverExtension');c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/'+shape));c.set_material(0,mat);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('L1RiverExtension'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
paths=[]
for side in [-1,1]:
 points=[]
 for i in range(15):
  y=side*(2250+i*400);t=max(0,(i-2)/12);x=side*(2200*t*t);points.append((x,y))
 for i,(x,y) in enumerate(points):
  # Ground strips leave an actual visible river opening instead of laying water over solid ground.
  for direction in [-1,1]:
   edge=x+direction*430;outer=direction*3250;width=abs(outer-edge)
   add('Bank%d_%d_%d'%(side,i,direction),((edge+outer)/2,y,-100),(width/100,4.2,2),soil)
  if i<len(points)-1:
   nx,ny=points[i+1];length=math.hypot(nx-x,ny-y);yaw=math.degrees(math.atan2(ny-y,nx-x));add('Water%d_%d'%(side,i),((x+nx)/2,(y+ny)/2,-140),((length+80)/100,8,.3),water,yaw=yaw)
  if i>1 and i%2==0:
   direction=1 if i%4==0 else -1;bx=x+direction*650
   add('Shoulder%d_%d'%(side,i),(bx,y,-80),(5.5,6,2.5),grass,'Sphere')
   add('Trunk%d_%d'%(side,i),(bx,y,300),(.75,.75,6),bark,'Cylinder');add('Crown%d_%d'%(side,i),(bx,y,650),(4.5,4,4.5),leaves,'Sphere')
 x,y=points[-1];add('HiddenEnd%d'%side,(x,y+side*150,80),(12,9,6),grass,'Sphere')
 paths.append(points)
assert all(str(a.get_actor_transform())==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made);assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/RiverExtension';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(new_visuals=len(made),hidden_visuals=hidden,paths=paths,protected_actors=len(protected),formal_unchanged=True),indent=2),encoding='utf-8')
