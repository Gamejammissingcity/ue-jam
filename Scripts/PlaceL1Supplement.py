"""Place the inspected supplement as visual-only dressing in the L1 art test."""
import hashlib
import json
import math
import sys
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0,str(ROOT/'Scripts'))
from L1WaterwheelTerrainProfile import BOUNDS,height
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/SupplementPlacement';OUT.mkdir(parents=True,exist_ok=True)
TAG='L1SupplementPlacement'
editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
lib=unreal.MaterialEditingLibrary
assert editor.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(scene.get_all_level_actors())
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()

def signature(a):
    p=a.get_actor_location();q=a.get_actor_rotation();v=a.get_actor_scale3d();c=a.get_component_by_class(unreal.StaticMeshComponent)
    return [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,v.x,v.y,v.z,str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]

protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,(unreal.WMNode,unreal.PlayerStart))}
for a in actors:
    if a.actor_has_tag(TAG):scene.destroy_actor(a)
actors=list(scene.get_all_level_actors())
source=json.loads((ROOT/'SourceArt/L1/TGJ_L1_20261101/Supplement/ue-import-report.json').read_text(encoding='utf-8'))
records={r['asset'].split('.')[-1]:r for r in source['meshes']}
master=assets.load_asset('/Game/Art/L1/Materials/TreeCelTest/M_L1_CelPainted');assert master
dest='/Game/Art/L1/Supplement/Materials/Cel';materials={}
for key,filename in source['bindings'].items():
    path=dest+'/MI_L1Supp_Cel_'+key
    mi=assets.load_asset(path) if assets.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_L1Supp_Cel_'+key,dest,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    lib.set_material_instance_parent(mi,master);lib.update_material_instance(mi)
    texture=assets.load_asset(source['textures'][filename]);lib.set_material_instance_texture_parameter_value(mi,'PaintTexture',texture)
    assert lib.get_material_instance_texture_parameter_value(mi,'PaintTexture')==texture
    colors=[(.63,.44,.21),(.40,.27,.12),(.21,.15,.075)]
    if key=='M_metal_02':colors=[(.32,.27,.18),(.19,.155,.10),(.10,.085,.055)]
    for name,color in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(mi,name,unreal.LinearColor(*color,1))
    for name,value in [('ToneCount',3),('CanopyNormalBlend',0),('TextureColorStrength',.55),('TextureDetailStrength',.12),('PaintScaleCm',55),('PaintBreakup',.065),('DarkThreshold',.38),('LightThreshold',.68),('EdgeSoftness',.012),('PaintPatchStrength',.07)]:lib.set_material_instance_scalar_parameter_value(mi,name,value)
    assert assets.save_loaded_asset(mi);materials[key]=mi

made=[];placement=[];grass_masks=[]
def ground(x,y):return height(x,y) if BOUNDS[0]<x<BOUNDS[2] and BOUNDS[1]<y<BOUNDS[3] else 0

def add(label,name,x,y,base=None,scale=(1,1,1),yaw=0,pitch=0,group='Workyard',mask=True):
    record=records[name];mesh=assets.load_asset(record['asset'])
    a=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
    a.set_actor_label('Supplement_'+label);a.set_folder_path('L1_ArtTest/19_SupplementPlacement/'+group)
    c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
    for slot in record['materials']:c.set_material(slot['slot'],materials[slot['source_material']])
    c.set_editor_property('affect_dynamic_indirect_lighting',False);c.set_editor_property('affect_distance_field_lighting',False)
    a.set_actor_scale3d(unreal.Vector(*scale));a.set_actor_rotation(unreal.Rotator(pitch=pitch,yaw=yaw),False)
    o,b=a.get_actor_bounds(False);v=a.get_actor_location();base=ground(x,y)-2 if base is None else base
    a.set_actor_location(unreal.Vector(v.x+x-o.x,v.y+y-o.y,v.z+base-o.z+b.z),False,False)
    a.tags=[unreal.Name(TAG),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
    o,b=a.get_actor_bounds(False)
    if mask:grass_masks.append([o.x,o.y,b.x+22,b.y+22])
    made.append(a);placement.append(dict(actor=a.get_actor_label(),mesh=mesh.get_path_name(),group=group,center_cm=[o.x,o.y,o.z],extent_cm=[b.x,b.y,b.z],base_cm=base,scale=scale,yaw=yaw,pitch=pitch))
    return a

def top(a):
    o,b=a.get_actor_bounds(False);return o.z+b.z

# A shallow timber plinth at the inn; original building and collision stay put.
add('Inn_Foundation','SM_L1Supp_SM_PROP_foundation_wood_05',1650,1500,base=-18,scale=(1.7,1.4,.25),group='Inn',mask=False)
pallet=add('Inn_CargoPallet','SM_L1Supp_diji',1040,1770,base=-3,scale=(.48,.55,.10),group='Inn')
crate=add('Inn_CrateLarge','SM_L1Supp_box1',1040,1770,base=top(pallet)-2,scale=(.9,.9,.9),yaw=-7,group='Inn')
add('Inn_CrateSmall','SM_L1Supp_box2',1040,1770,base=top(crate)-2,scale=(.8,.8,.8),yaw=8,group='Inn')
add('Inn_BarrelStack','SM_L1Supp_1',1010,1510,scale=(.85,.85,.85),yaw=10,group='Inn')
add('Inn_BarrelSingle','SM_L1Supp_2',1060,1330,scale=(.85,.85,.85),yaw=-12,group='Inn')

# The waterwheel service area is east of the mechanism and its interaction lane.
pallet=add('Repair_Pallet','SM_L1Supp_SM_PROP_foundation_wood_02',2090,-650,scale=(.8,.8,.12))
add('Repair_Barrel','SM_L1Supp_2',2040,-650,base=top(pallet)-1,scale=(.8,.8,.8),yaw=15)
add('Repair_Crate','SM_L1Supp_box2',2140,-650,base=top(pallet)-1,scale=(.65,.65,.65),yaw=-5)
board=add('Repair_LoosePlankA','SM_L1Supp_2_001',2350,-830,scale=(.6,.7,.7),yaw=-15,pitch=90)
add('Repair_LoosePlankB','SM_L1Supp_3',2350,-825,base=top(board)-2,scale=(.65,.7,.7),yaw=-9,pitch=90)
add('Repair_SparePost','SM_L1Supp_1_001',2290,-650,scale=(.7,.7,.7),yaw=12)

# Replace only the old rail's display copy with human-scale wood panels.
retired=[]
for a in actors:
    if a.get_actor_label().startswith('Render_DockRail_'):
        c=a.get_component_by_class(unreal.StaticMeshComponent);assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
        c.set_visibility(False,False);a.set_actor_hidden_in_game(True);retired.append(a.get_actor_label())
assert len(retired)==2,retired
variants=[('SM_L1Supp_1_002',0,208.8127),('SM_L1Supp_2_002',90,213.464),('SM_L1Supp_3_001',0,206.5718)]
for row,y in enumerate([365,835]):
    for i in range(8):
        name,yaw,length=variants[(i+row)%3];k=200/length
        add('DockRail_%d_%d'%(row,i),name,-275+i*200,y,base=6,scale=(k,k,.94),yaw=yaw,group='Dock',mask=False)
    for i,x in enumerate([-375,1225]):
        add('DockEndPost_%d_%d'%(row,i),'SM_L1Supp_1_001',x,y,base=4,scale=(.75,.75,.96),group='Dock',mask=False)

# Keep the original cel-test log and add two smaller pieces as a timber group.
log=next(a for a in actors if a.get_actor_label()=='CelTest_LogSpiral')
log.set_folder_path('L1_ArtTest/19_SupplementPlacement/Timber')
for i,(x,y,k,yaw) in enumerate([(2110,-1790,.46,32),(2240,-1880,.40,18)]):
    add('Timber_Log_'+str(i),'SM_L1Supp_Log',x,y,scale=(k,k,k),yaw=yaw,group='Timber')
o,b=log.get_actor_bounds(False);grass_masks.append([o.x,o.y,b.x+12,b.y+12])

# Remove grass under opaque crates/platforms and logs, retaining other samples.
graphs=[];expected=0
for graph_name,volume_name in [('PCG_L1_Grass_FromTemplate','PCG_L1_BankGrass'),('PCG_L1_WaterwheelGarden','PCG_L1_WaterwheelGarden')]:
    graph=assets.load_asset('/Game/Art/L1/PCG/'+graph_name);settings=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGCreatePointsSettings));points=list(settings.get_editor_property('points_to_create'))
    remaining=[p for p in points if not any(abs(p.transform.translation.x-x)<rx and abs(p.transform.translation.y-y)<ry for x,y,rx,ry in grass_masks)]
    settings.set_editor_property('points_to_create',remaining);assert assets.save_loaded_asset(graph)
    volume=next(a for a in actors if a.get_actor_label()==volume_name);volume.get_component_by_class(unreal.PCGComponent).generate_local(True)
    graphs.append(dict(graph=graph_name,before=len(points),after=len(remaining),removed=len(points)-len(remaining)));expected+=len(remaining)

assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
used={r['mesh'] for r in placement};assert len(used)==14,len(used)
start=time.monotonic()
def finish(dt):
    if time.monotonic()-start<24:return
    unreal.unregister_slate_post_tick_callback(handle)
    actual=sum(c.get_instance_count() for a in scene.get_all_level_actors() for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent))
    assert actual==expected,(actual,expected)
    assert all(not a.get_actor_enable_collision() and a.get_component_by_class(unreal.StaticMeshComponent).get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for a in made)
    assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
    assert editor.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    result=dict(new_visual_actors=len(made),unique_supplement_meshes=len(used),cel_instances=len(materials),retired_rail_displays=retired,protected_actors=len(protected),formal_unchanged=True,formal_sha256=formal_hash,pcg=graphs,grass_instances=actual,placement=placement)
    (OUT/'report.json').write_text(json.dumps(result,indent=2),encoding='utf-8');unreal.log('L1_SUPPLEMENT_PLACED_OK '+str(len(made)))
    if globals().get('CAPTURE_SUPPLEMENT',False):
        p=ROOT/'Artifacts/CaptureSupplementPlacementPIE.py';exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
    else:unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(finish)
