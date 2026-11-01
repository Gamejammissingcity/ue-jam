import unreal,json,hashlib,random,math
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('L1LandscapePolish') for a in actors),'Already polished'
f=root/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest()
protected={a.get_name():str(a.get_actor_transform()) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
def material(name,color):
 m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Art/L1/Materials/ShoreSample',unreal.Material,unreal.MaterialFactoryNew());n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);n.set_editor_property('constant',unreal.LinearColor(*color,1));unreal.MaterialEditingLibrary.connect_material_property(n,'',unreal.MaterialProperty.MP_BASE_COLOR);unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m);return m
meadow=material('M_OuterMeadow',(.24,.30,.14));ridge=material('M_DistantRidge',(.26,.35,.38));far=material('M_FarRidge',(.36,.44,.48));soil=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Soil');grass=unreal.load_asset('/Game/Art/L1/Materials/ShoreSample/M_Shore_Grass')
made=[]
def add(name,shape,loc,scale,mat):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc));a.set_actor_label('LandscapePolish_'+name);a.set_folder_path('L1_ArtTest/08_LandscapePolish');c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/'+shape));c.set_material(0,mat);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('L1LandscapePolish'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
# Outside original bank bounds; top surfaces meet z=0 without covering playable ground.
for side in [-1,1]:
 add('SideApron'+str(side),'Cube',(side*3190,0,-25),(4,44,0.5),soil)
 for x in [-1700,1700]:add('EndApron%d_%d'%(side,x),'Cube',(x,side*2390,-25),(26,4,.5),soil)
random.seed(71)
for a in actors:
 label=a.get_actor_label();c=a.get_component_by_class(unreal.StaticMeshComponent)
 if label.startswith('Background_Ground'):
  c.set_material(0,meadow);v=a.get_actor_location();a.set_actor_location(unreal.Vector(v.x,v.y,-100),False,False)
 if label.startswith('Background_Ridge'):
  c.set_material(0,ridge);v=a.get_actor_scale3d();a.set_actor_scale3d(unreal.Vector(v.x*1.3,v.y*1.3,v.z*random.uniform(.65,1.25)))
 if label=='Background_SkyBackdrop':
  c.set_editor_property('visible_in_real_time_sky_captures',False)
  m=c.get_material(0);m.set_editor_property('is_sky',True);unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
for i in range(20):
 angle=i*math.tau/20
 add('FarRidge'+str(i),'Sphere',(math.cos(angle)*20000,math.sin(angle)*18000,-900),(70,55,random.uniform(17,30)),far)
# Low broad grass shoulders break the rectangular apron edge, outside the collision boundary.
for side in [-1,1]:
 for i in range(9):
  y=-2100+i*525
  add('Shoulder%d_%d'%(side,i),'Sphere',(side*3500,y,-95),(8,7,2.2+random.random()),grass)
assert all(str(a.get_actor_transform())==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made)
assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
out=root/'SourceArt/L1/TGJ_L1_20261031/Background';(out/'polish-report.json').write_text(json.dumps(dict(new_visuals=len(made),protected_actors=len(protected),formal_unchanged=True,no_new_collision=True),indent=2),encoding='utf-8')
