import unreal,random,math,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors());random.seed(108)
f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest()
protected={a.get_name():str(a.get_actor_transform()) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
# Irregular groves alternate with open views across the river and toward distant ridges.
groups=[(-7200,-4000),(-7200,1800),(-4700,5800),(1200,6200),(7200,3300),(7600,-1500),(2600,-6000),(-2400,-6500)]
changes=[]
for a in actors:
 label=a.get_actor_label()
 if label.startswith(('Background_ForestTrunk','Background_ForestCrown')):
  crown='Crown' in label;i=int(label.split('Crown' if crown else 'Trunk')[-1]);rng=random.Random(600+i);gx,gy=groups[i%len(groups)];x=gx+rng.uniform(-900,900);y=gy+rng.uniform(-700,700);height=rng.uniform(650,1250);width=rng.uniform(4,7)
  a.set_actor_location(unreal.Vector(x,y,height-50 if crown else height/2-50),False,False);a.set_actor_scale3d(unreal.Vector(width,width*.85,width*1.1) if crown else unreal.Vector(.9,.9,height/100));changes.append(label)
 if label.startswith('Background_Ridge'):
  i=int(label.split('Ridge')[-1]);ang=i*math.tau/16+.06*math.sin(i*2);height=[20,13,24,16,11,19,27,15][i%8];a.set_actor_location(unreal.Vector(math.cos(ang)*15500,math.sin(ang)*14000,-850),False,False);a.set_actor_scale3d(unreal.Vector(65+12*math.sin(i),45+10*math.cos(i),height));a.set_actor_rotation(unreal.Rotator(yaw=i*29),False);changes.append(label)
 if label.startswith('LandscapePolish_FarRidge'):
  i=int(label.split('FarRidge')[-1]);ang=i*math.tau/20+.07;v=a.get_actor_scale3d();a.set_actor_location(unreal.Vector(math.cos(ang)*22000,math.sin(ang)*20000,-1000),False,False);a.set_actor_scale3d(unreal.Vector(v.x*1.2,v.y,18+9*(.5+.5*math.sin(i*1.7))));changes.append(label)
assert all(str(a.get_actor_transform())==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
(r/'SourceArt/L1/TGJ_L1_20261031/Background/player-composition-report.json').write_text(json.dumps(dict(changed_actors=len(changes),groves=groups,protected_actors=len(protected),formal_unchanged=True),indent=2),encoding='utf-8')
