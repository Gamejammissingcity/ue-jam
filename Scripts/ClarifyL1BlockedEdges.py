import unreal,json,hashlib,random,math
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1BoundaryReadability') for a in actors),'Already built'
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();c=a.get_component_by_class(unreal.StaticMeshComponent);return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z,str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]
protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode) or isinstance(a,unreal.PlayerStart)}
f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();stone=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Stone');leaves=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Leaves');random.seed(712);made=[]
def add(label,loc,scale,mat):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc));a.set_actor_label('BlockedEdge_'+label);a.set_folder_path('L1_ArtTest/13_BlockedEdges');c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'));c.set_material(0,mat);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('L1BoundaryReadability'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
# Natural visual cover wraps the existing wall collision. The river opening stays visibly open.
for side in [-1,1]:
 for i in range(11):
  y=-2200+i*440
  add('SideRock%d_%d'%(side,i),(side*3310,y,100),(6.2,6.6,7+random.uniform(-.5,.5)),stone)
  add('SideThicket%d_%d'%(side,i),(side*3340,y+80,390),(6.5,7.2,5+random.random()),leaves)
 for i,x in enumerate([-2820,-2380,-1940,-1500,-1060,-620,620,1060,1500,1940,2380,2820]):
  add('EndRock%d_%d'%(side,i),(x,side*2490,100),(6.6,6.2,7+random.uniform(-.5,.5)),stone)
  add('EndThicket%d_%d'%(side,i),(x+40,side*2520,390),(7.2,6.5,5+random.random()),leaves)
# Check visual dressing does not invade interaction safe envelopes.
nodes=[a for a in actors if isinstance(a,unreal.WMNode)];clearances=[]
for a in made:
 o,ex=a.get_actor_bounds(False)
 for n in nodes:
  v=n.get_actor_location();dx=max(abs(v.x-o.x)-ex.x,0);dy=max(abs(v.y-o.y)-ex.y,0);d=math.hypot(dx,dy);assert d>160,(a.get_actor_label(),n.get_actor_label(),d)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made);assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=r/'SourceArt/L1/TGJ_L1_20261031/BlockedEdges';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(dict(new_visuals=len(made),protected_actors=len(protected),formal_unchanged=True,interaction_clearance_cm=160,collision_policy='Existing proxies retained; new visuals have no collision',river_opening_preserved=True),indent=2),encoding='utf-8')
