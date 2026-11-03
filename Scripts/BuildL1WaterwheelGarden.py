"""Local visual-only planting study. Run in the full editor; safe to rebuild its own tag."""
import hashlib
import json
import math
import random
import time
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
OUT = ROOT / 'SourceArt/L1/TGJ_L1_20261101/WaterwheelGarden'
OUT.mkdir(parents=True, exist_ok=True)
LEVEL = '/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
BASE = '/Game/Art/Quaternius/Nature'
DEST = '/Game/Art/L1/Materials/WaterwheelGarden'
TAG = 'L1WaterwheelGarden'
editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors_api = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
assert editor.load_level(LEVEL)
actors = list(actors_api.get_all_level_actors())
formal = ROOT / 'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash = hashlib.sha256(formal.read_bytes()).hexdigest()

def signature(a):
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
    return [[p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z], str(c.get_collision_enabled()) if c else '', [str(t) for t in a.tags]]

protected = {a.get_name(): signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a, (unreal.WMNode, unreal.PlayerStart))}
for a in actors:
    if a.actor_has_tag(TAG):
        actors_api.destroy_actor(a)
actors = list(actors_api.get_all_level_actors())
rng = random.Random(11012026)
made = []
meshes = {}

def mesh(name):
    if name not in meshes:
        meshes[name] = unreal.load_asset(BASE + '/Meshes/SM_' + name)
        assert meshes[name], name
    return meshes[name]

ground_path = DEST + '/MI_Waterwheel_Ground'
ground = assets.load_asset(ground_path) if assets.does_asset_exist(ground_path) else assets.duplicate_asset('/Game/Art/L1/Materials/Ground/MI_L1_GroundSample', ground_path)
lib = unreal.MaterialEditingLibrary
for key, value in [('SampleMin', (400,-2130,0)), ('SampleMax',(2930,180,0)), ('GrassColor',(.065,.145,.018)), ('SoilColor',(.25,.16,.067))]:
    lib.set_material_instance_vector_parameter_value(ground,key,unreal.LinearColor(*value,1))
for key,value in [('TextureStrength',.32),('NormalStrength',.13),('PathHalfWidth',150),('EdgeBreakupCm',90),('TransitionWidthCm',80)]:
    lib.set_material_instance_scalar_parameter_value(ground,key,value)
assets.save_loaded_asset(ground)
for a in actors:
    if a.get_actor_label() == 'Render_EastBank_0' or (a.get_actor_label().startswith('ShoreSample_GrassPatch') and a.get_actor_location().y < 100):
        a.get_component_by_class(unreal.StaticMeshComponent).set_material(0,ground)

def tinted_material(source, name, tint):
    path = DEST + '/' + name
    m = assets.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(BASE+'/Materials/'+source,path)
    # Rebuild only the private copy, leaving shared source materials untouched.
    expressions = lib.get_material_expressions(m)
    texture = next(n.get_editor_property('texture') for n in expressions if isinstance(n,unreal.MaterialExpressionTextureSample))
    lib.delete_all_material_expressions(m)
    m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('tangent_space_normal',False)
    normal=lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector)
    normal.set_editor_property('constant',unreal.LinearColor(0,0,1,1))
    assert lib.connect_material_property(normal,'',unreal.MaterialProperty.MP_NORMAL)
    t = lib.create_material_expression(m,unreal.MaterialExpressionTextureSample);t.set_editor_property('texture',texture)
    color = lib.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);color.set_editor_property('constant',unreal.LinearColor(*tint,1))
    gray=lib.create_material_expression(m,unreal.MaterialExpressionCustom)
    gray.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inp=unreal.CustomInput();inp.set_editor_property('input_name','C');gray.set_editor_property('inputs',[inp])
    gray.set_editor_property('code','return lerp(C,dot(C,float3(.2126,.7152,.0722)).xxx,.85);')
    assert lib.connect_material_expressions(t,'RGB',gray,'C')
    mul = lib.create_material_expression(m,unreal.MaterialExpressionMultiply)
    lib.connect_material_expressions(gray,'',mul,'A');lib.connect_material_expressions(color,'',mul,'B')
    lib.connect_material_property(mul,'',unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(t,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
    transmission=lib.create_material_expression(m,unreal.MaterialExpressionMultiply)
    strength=lib.create_material_expression(m,unreal.MaterialExpressionConstant);strength.set_editor_property('r',.18)
    lib.connect_material_expressions(mul,'',transmission,'A');lib.connect_material_expressions(strength,'',transmission,'B')
    lib.connect_material_property(transmission,'',unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    rough = lib.create_material_expression(m,unreal.MaterialExpressionConstant);rough.set_editor_property('r',.92)
    lib.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    lib.set_material_usage(m,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    lib.recompile_material(m);assets.save_loaded_asset(m)
    return m

grass_mat = tinted_material('M_Grass','M_Waterwheel_Grass',(.13,.28,.018))
leaf_mat = tinted_material('M_Leaves','M_Waterwheel_Undergrowth',(.16,.30,.035))
bush_mat = tinted_material('M_Leaves_TwistedTree','M_Waterwheel_Bushes',(.16,.34,.035))
for a in actors:
    v=a.get_actor_location();c=a.get_component_by_class(unreal.StaticMeshComponent)
    if c and a.get_actor_label().startswith('QN_Bushes_') and 2250<v.x<2900 and -2120<v.y<130:
        c.set_material(0,bush_mat)

# Low rises sit outside the route. Their analytic tops also drive grass height.
rises = [(2440,-1480,340,430,25),(2610,-640,320,410,33),(2240,-1920,340,200,18),(610,-1850,180,230,12)]

def height(x,y):
    z=0
    for cx,cy,rx,ry,h in rises:
        q=((x-cx)/rx)**2+((y-cy)/ry)**2
        if q<1:
            z=max(z,-h+2*h*math.sqrt(1-q))
    return z

def actor(name,asset,x,y,z,scale,yaw=0,material=None):
    a=actors_api.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,z),unreal.Rotator(yaw=yaw))
    a.set_actor_label('WaterwheelGarden_'+name);a.set_folder_path('L1_ArtTest/16_WaterwheelGarden')
    c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(asset)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
    a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name(TAG),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
    if material:c.set_material(0,material)
    made.append(a)
    return a

for i,(x,y,rx,ry,h) in enumerate(rises):
    actor('LowRise_'+str(i),unreal.load_asset('/Engine/BasicShapes/Sphere'),x,y,-h,(rx/50,ry/50,2*h/50),material=ground)

def plant(name,x,y,k,label=None):
    m=mesh(name);b=m.get_bounds();z=height(x,y)-(b.origin.z-b.box_extent.z)*k-1
    a=actor(label or name+'_'+str(len(made)),m,x,y,z,(k,k,k),rng.uniform(-180,180))
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    for i,slot in enumerate(m.static_materials):
        source=m.get_material(i).get_name()
        if source=='M_Grass':c.set_material(i,grass_mat)
        elif source=='M_Leaves':c.set_material(i,leaf_mat)
        elif source=='M_Leaves_TwistedTree':c.set_material(i,bush_mat)
    if name in ['Fern_1','Plant_1','Plant_7','Flower_3_Group']:
        c.set_cast_shadow(False)
    return a

# Frame the opening with unequal tree groups, rather than lining the route.
for name,x,y,k in [('CommonTree_2',2660,-1510,1.02),('CommonTree_4',2820,-720,.86),('CommonTree_1',2460,-2020,.82),('CommonTree_5',760,-1980,.66)]:
    plant(name,x,y,k)

groups=[(2280,-1510),(2660,-1050),(2310,-1930),(600,-1710),(2440,-380)]
for i,(x,y) in enumerate(groups):
    plant('Rock_Medium_'+str(i%3+1),x,y,rng.uniform(.30,.46),'RockGroup_'+str(i))
    for j in range(3):
        theta=rng.uniform(0,math.tau);d=rng.uniform(65,135)
        plant('Rock_Medium_'+str((i+j+1)%3+1),x+math.cos(theta)*d,y+math.sin(theta)*d,rng.uniform(.08,.17))
    for j in range(5):
        theta=rng.uniform(0,math.tau);d=rng.uniform(65,165)
        plant(['Fern_1','Plant_1','Bush_Common','Flower_3_Group','Plant_7'][j],x+math.cos(theta)*d,y+math.sin(theta)*d,[.13,.45,.40,.29,.65][j])

nodes=[a.get_actor_location() for a in actors if isinstance(a,unreal.WMNode)]
def local(x,y):return 430<x<2900 and -2120<y<130
def allowed(x,y):
    if 580<x<1750 and -1610<y<80:return False  # canal, wheel and gate assembly
    if any(math.hypot(x-v.x,y-v.y)<230 for v in nodes):return False
    pathx=1700+.15*(y+150)
    if abs(x-pathx)<160:return False
    return True

# Replace only the study area's old uniform points. All other banks retain theirs.
main=assets.load_asset('/Game/Art/L1/PCG/PCG_L1_Grass_FromTemplate')
main_settings=next(n.get_settings() for n in main.nodes if isinstance(n.get_settings(),unreal.PCGCreatePointsSettings))
old_points=list(main_settings.get_editor_property('points_to_create'))
outside=[p for p in old_points if not local(p.transform.translation.x,p.transform.translation.y)]
main_settings.set_editor_property('points_to_create',outside);assets.save_loaded_asset(main)
local_path='/Game/Art/L1/PCG/PCG_L1_WaterwheelGarden'
graph=assets.load_asset(local_path) if assets.does_asset_exist(local_path) else assets.duplicate_asset(main.get_path_name().split('.')[0],local_path)
settings=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGCreatePointsSettings))
points=[]
for ix in range(82):
    for iy in range(74):
        x=450+ix*30+rng.uniform(-11,11);y=-2100+iy*30+rng.uniform(-11,11)
        if not local(x,y) or not allowed(x,y):continue
        patch=.53+.24*math.sin(x*.008+math.sin(y*.005))+.18*math.cos(y*.011-x*.003)
        if rng.random()>patch:continue
        k=rng.uniform(.18,.30)
        p=unreal.PCGPoint();p.transform=unreal.Transform(location=unreal.Vector(x,y,height(x,y)+1),rotation=unreal.Rotator(yaw=rng.uniform(-180,180)),scale=unreal.Vector(k,k,k*rng.uniform(.72,1.1)));p.seed=len(points)+1101;p.density=1;points.append(p)
settings.set_editor_property('points_to_create',points)
spawner=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGStaticMeshSpawnerSettings))
selector=spawner.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'))
for entry in entries:
    desc=entry.get_editor_property('descriptor');m=desc.get_editor_property('static_mesh')
    desc.set_editor_property('cast_shadow',False)
    entry.set_editor_property('weight',12 if 'Short' in m.get_name() else 1)
    desc.set_editor_property('override_materials',[grass_mat if m.get_material(i).get_name()=='M_Grass' else leaf_mat for i in range(len(m.static_materials))]);entry.set_editor_property('descriptor',desc)
selector.set_editor_property('mesh_entries',entries);assets.save_loaded_asset(graph)
volume=actors_api.spawn_actor_from_class(unreal.PCGVolume,unreal.Vector());volume.set_actor_label('PCG_L1_WaterwheelGarden');volume.set_folder_path('L1_ArtTest/16_WaterwheelGarden');volume.tags=[unreal.Name(TAG)]
component=volume.get_component_by_class(unreal.PCGComponent);component.set_graph(graph);component.generate_local(True)
main_volume=next(a for a in actors if a.get_actor_label()=='PCG_L1_BankGrass');main_volume.get_component_by_class(unreal.PCGComponent).generate_local(True)
start=time.monotonic()

def finish(dt):
    if time.monotonic()-start<25:return
    unreal.unregister_slate_post_tick_callback(handle)
    total=0;components=0
    for a in actors_api.get_all_level_actors():
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            if c.get_instance_count():
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);total+=c.get_instance_count();components+=1
    assert total==len(outside)+len(points),(total,len(outside),len(points))
    changed={a.get_name():[protected[a.get_name()],signature(a)] for a in actors if a.get_name() in protected and signature(a)!=protected[a.get_name()]}
    (OUT/'protected-diff.json').write_text(json.dumps(changed,indent=2),encoding='utf-8')
    assert not changed,changed
    assert all(not a.get_actor_enable_collision() for a in made)
    assert editor.save_current_level()
    assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    report=dict(local_grass_instances=len(points),outside_grass_instances=len(outside),total_grass_instances=total,instance_components=components,new_visual_actors=len(made),protected_actors=len(protected),formal_sha256=formal_hash,formal_unchanged=True,route_clearance_cm=160,interaction_clearance_cm=230,seed=11012026,local_bounds_cm=[430,-2120,2900,130],new_source_assets=False)
    (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    unreal.log('WATERWHEEL_GARDEN_OK '+json.dumps(report))
    if globals().get('CAPTURE_WATERWHEEL',False):
        capture=ROOT/'Artifacts/CaptureWaterwheelGardenPIE.py'
        exec(compile(capture.read_text(encoding='utf-8-sig'),str(capture),'exec'),globals())
    else:
        unreal.SystemLibrary.quit_editor()

handle=unreal.register_slate_post_tick_callback(finish)
