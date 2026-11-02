"""Apply generated visual terrain, then resample existing local decoration."""
import hashlib
import json
import sys
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
sys.path.insert(0,str(ROOT/'Scripts'))
from L1WaterwheelTerrainProfile import BOUNDS, ORIGIN, height, old_height

OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/WaterwheelTerrain'
editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
assert editor.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(scene.get_all_level_actors())
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()

def signature(a):
    p=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();c=a.get_component_by_class(unreal.StaticMeshComponent)
    return [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z,str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]

protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,(unreal.WMNode,unreal.PlayerStart))}
mesh=assets.load_asset('/Game/Art/L1/Meshes/Terrain/SM_L1_WaterwheelTerrain');assert mesh
b=mesh.get_bounds()
assert abs(b.box_extent.x-1235)<1 and abs(b.box_extent.y-1125)<1 and b.box_extent.z<40,str(b)
parent_path='/Game/Art/L1/Materials/WaterwheelGarden/M_WaterwheelTerrain'
parent=assets.load_asset(parent_path) if assets.does_asset_exist(parent_path) else assets.duplicate_asset('/Game/Art/L1/Materials/Ground/M_L1_GrassSoilWet',parent_path)
parent.set_editor_property('two_sided',True)
unreal.MaterialEditingLibrary.recompile_material(parent);assets.save_loaded_asset(parent)
ground_path='/Game/Art/L1/Materials/WaterwheelGarden/MI_WaterwheelTerrain'
ground=assets.load_asset(ground_path) if assets.does_asset_exist(ground_path) else assets.duplicate_asset('/Game/Art/L1/Materials/WaterwheelGarden/MI_Waterwheel_Ground',ground_path)
unreal.MaterialEditingLibrary.set_material_instance_parent(ground,parent);assets.save_loaded_asset(ground)
mesh.set_material(0,ground);assets.save_loaded_asset(mesh)
terrain=next((a for a in actors if a.get_actor_label()=='WaterwheelTerrain_ContinuousGround'),None)
if not terrain:terrain=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(ORIGIN[0],ORIGIN[1],0))
terrain.set_actor_label('WaterwheelTerrain_ContinuousGround');terrain.set_folder_path('L1_ArtTest/17_WaterwheelTerrain');terrain.tags=[unreal.Name('L1WaterwheelTerrain'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
component=terrain.get_component_by_class(unreal.StaticMeshComponent);component.set_static_mesh(mesh);component.set_material(0,ground);component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);terrain.set_actor_enable_collision(False)
hidden=[]
for a in actors:
    if a.get_actor_label().startswith('WaterwheelGarden_LowRise_'):
        a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False,False);a.set_actor_hidden_in_game(True);hidden.append(a.get_actor_label())

baseline_path=OUT/'decoration-baseline.json'
baseline=json.loads(baseline_path.read_text(encoding='utf-8')) if baseline_path.exists() else {}
adjusted=[]
for a in actors:
    label=a.get_actor_label();v=a.get_actor_location();c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.get_editor_property('visible') or a.get_name() in protected:continue
    if not (BOUNDS[0]<v.x<BOUNDS[2] and BOUNDS[1]<v.y<BOUNDS[3]):continue
    if not label.startswith(('WaterwheelGarden_','QN_Trees_','QN_Bushes_','QN_Rocks_','QN_Plants_')):continue
    if label not in baseline:baseline[label]=[v.x,v.y,v.z]
    x,y,z=baseline[label]
    delta=height(x,y)-(old_height(x,y) if label.startswith('WaterwheelGarden_') else 0)
    a.set_actor_location(unreal.Vector(x,y,z+delta),False,False);adjusted.append(label)
baseline_path.write_text(json.dumps(baseline,indent=2),encoding='utf-8')

graph=assets.load_asset('/Game/Art/L1/PCG/PCG_L1_WaterwheelGarden')
settings=next(n.get_settings() for n in graph.nodes if isinstance(n.get_settings(),unreal.PCGCreatePointsSettings))
points=list(settings.get_editor_property('points_to_create'))
for p in points:
    t=p.transform;v=t.translation;t.translation=unreal.Vector(v.x,v.y,height(v.x,v.y)+1);p.transform=t
settings.set_editor_property('points_to_create',points);assets.save_loaded_asset(graph)
volume=next(a for a in actors if a.get_actor_label()=='PCG_L1_WaterwheelGarden')
volume.get_component_by_class(unreal.PCGComponent).generate_local(True)
start=time.monotonic()

def finish(dt):
    if time.monotonic()-start<22:return
    unreal.unregister_slate_post_tick_callback(handle)
    assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
    grass=[]
    for a in scene.get_all_level_actors():
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                v=c.get_instance_transform(i,True).translation
                if not (BOUNDS[0]<v.x<BOUNDS[2] and BOUNDS[1]<v.y<BOUNDS[3]):continue
                assert abs(v.z-height(v.x,v.y)-1)<.1,(v,height(v.x,v.y))
                grass.append([v.x,v.y,v.z])
    assert len(grass)==len(points),(len(grass),len(points))
    assert component.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
    assert editor.save_current_level()
    assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    report=dict(mesh=mesh.get_path_name(),hidden_old_rises=hidden,decorations_reprojected=len(adjusted),grass_instances_reprojected=len(points),grass_surface_verified=len(grass),protected_actors=len(protected),formal_unchanged=True,formal_sha256=formal_hash,collision='visual only; original route collision retained',height_range_cm=[.6,67.963],generated_geometry=True,new_textures=False)
    (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('WATERWHEEL_TERRAIN_OK '+json.dumps(report))
    if globals().get('CAPTURE_TERRAIN',False):
        capture=ROOT/'Artifacts/CaptureWaterwheelTerrainPIE.py'
        exec(compile(capture.read_text(encoding='utf-8-sig'),str(capture),'exec'),globals())
    else:unreal.SystemLibrary.quit_editor()

handle=unreal.register_slate_post_tick_callback(finish)
