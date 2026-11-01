import unreal,json,hashlib,random
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve()
e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(s.get_all_level_actors())
assert not any(a.actor_has_tag('L1ShoreSample') for a in actors),'Sample already exists'
formal=root/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'; before=hashlib.sha256(formal.read_bytes()).hexdigest()
protected={a.get_name():str(a.get_actor_transform()) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
path='/Game/Art/L1/Materials/ShoreSample';unreal.EditorAssetLibrary.make_directory(path)
colors={'Grass':(.24,.32,.09),'Leaves':(.16,.25,.08),'LeavesLight':(.32,.40,.12),'Soil':(.27,.18,.10),'Stone':(.30,.33,.28),'Bark':(.18,.10,.045)}
mats={}
for name,col in colors.items():
 m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Shore_'+name,path,unreal.Material,unreal.MaterialFactoryNew())
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant3Vector)
 n.set_editor_property('constant',unreal.LinearColor(*col,1))
 unreal.MaterialEditingLibrary.connect_material_property(n,'',unreal.MaterialProperty.MP_BASE_COLOR)
 r=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant);r.set_editor_property('r',.88)
 unreal.MaterialEditingLibrary.connect_material_property(r,'',unreal.MaterialProperty.MP_ROUGHNESS)
 unreal.MaterialEditingLibrary.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m);mats[name]=m
made=[]
def add(name,shape,loc,scale,mat):
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc));a.set_actor_label('ShoreSample_'+name);a.set_folder_path('L1_ArtTest/05_ShoreSample/'+mat)
 c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/'+shape));c.set_material(0,mats[mat]);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('VisualOnly'),unreal.Name('NoCollision'),unreal.Name('L1ShoreSample')];made.append(a)
# Frame the east bank from its outer edge; keep all gameplay corridors clear.
for i,(x,y) in enumerate([(2720,1900),(2750,1250),(2780,450),(2750,-1750),(2200,-2000)]):
 add('Trunk'+str(i),'Cylinder',(x,y,240),(.65,.65,4.8),'Bark')
 for j,(dx,dy,z,sz) in enumerate([(0,0,570,3.8),(-110,20,500,2.7),(90,65,520,2.8)]):add('Crown%d_%d'%(i,j),'Sphere',(x+dx,y+dy,z),(sz,sz*.85,sz*.8),'LeavesLight' if j==1 else 'Leaves')
random.seed(17)
for i in range(22):
 y=-1950+i*180;x=2550+random.uniform(-85,85)
 add('Shrub'+str(i),'Sphere',(x,y,45),(.9+random.random(),.8,.8),'Leaves')
for i,y in enumerate([-1900,-1700,-1500,-1300,1250,1450,1650,1850]):
 add('BankStone'+str(i),'Sphere',(430,y,-35),(.75,1.25,.65),'Stone')
 add('GrassPatch'+str(i),'Sphere',(570,y,1),(1.7,1.3,.035),'Grass')
 for j in range(3):add('GrassTuft%d_%d'%(i,j),'Cone',(530+j*35,y+45,20),(.25,.25,.6),'Grass')
for a in actors:
 if a.actor_has_tag('GrayboxFallbackVisual') and 'EastBank' in a.get_actor_label():a.get_component_by_class(unreal.StaticMeshComponent).set_material(0,mats['Soil'])
 if isinstance(a,unreal.DirectionalLight):
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_light_color(unreal.LinearColor(1,.88,.70,1));a.set_actor_rotation(unreal.Rotator(-35,-35,0),False)
assert all(str(a.get_actor_transform())==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert all(not a.get_actor_enable_collision() for a in made)
assert e.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==before
out=root/'SourceArt/L1/TGJ_L1_20261031/ShoreSample';out.mkdir(exist_ok=True)
(out/'report.json').write_text(json.dumps(dict(visual_count=len(made),protected_actor_count=len(protected),formal_unchanged=True,placeholder_geometry=True,actors=[a.get_actor_label() for a in made]),indent=2),encoding='utf-8')
unreal.log('L1_SHORE_SAMPLE_OK')
