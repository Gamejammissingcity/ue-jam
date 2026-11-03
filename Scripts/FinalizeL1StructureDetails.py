"""Replace trial loose boards with rigid-aligned batched decks, then verify final dimensions."""
import hashlib
import json
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);lib=unreal.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
report=json.loads((OUT/'bridge-alignment.json').read_text(encoding='utf-8'))
opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
opt.automated_import_should_detect_type=False;opt.import_materials=False;opt.import_textures=False
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
opt.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.OBJ 0')
dest='/Game/Art/L1/Meshes/StructureRepair';made=[]
for rec in report['decks']:
    path=dest+'/'+rec['name']
    if not assets.does_asset_exist(path):
        t=unreal.AssetImportTask();t.filename=str(OUT/(rec['name']+'.obj'));t.destination_path=dest;t.destination_name=rec['name']
        t.automated=True;t.save=True;t.options=opt;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    mesh=unreal.load_asset(path);assert mesh
    label='Repair_FinalDeck_'+rec['name'].split('_')[-1]
    actor=next((a for a in scene.get_all_level_actors() if a.get_actor_label()==label),None)
    if not actor:actor=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
    actor.set_actor_label(label)
    actor.set_folder_path('L1_ArtTest/21_StructureRepair')
    actor.tags=[unreal.Name(v) for v in ['L1StructureRepair','VisualOnly','NoCollision']+(['Memory'] if rec['name'].endswith('Memory') else [])]
    c=actor.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);actor.set_actor_enable_collision(False)
    slots=[]
    for i,slot in enumerate(mesh.static_materials):
        key=str(slot.get_editor_property('imported_material_slot_name'))
        material=unreal.load_asset('/Game/Art/L1/Materials/StructureRepair/MI_Timber') if 'Underlay' in key else unreal.load_asset('/Game/Art/L1/Supplement/Materials/Cel/MI_L1Supp_Cel_M_wood_planks_05')
        c.set_material(i,material);slots.append(key)
    o,e=actor.get_actor_bounds(False)
    assert abs(o.y-600)<1 and abs(o.x-(rec['start_cm']+rec['end_cm'])/2)<3,(o,e)
    made.append(dict(actor=actor.get_name(),label=actor.get_actor_label(),slots=slots,center=[o.x,o.y,o.z],extent=[e.x,e.y,e.z]))
retired=[]
for a in scene.get_all_level_actors():
    if a.get_actor_label().startswith(('Repair_Bridge_East_','Repair_Bridge_West_','Repair_Bridge_Memory_')):
        a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False,False);a.set_actor_hidden_in_game(True);retired.append(a.get_name())
assert len(retired)==150,len(retired)
rail_changes=[]
for a in scene.get_all_level_actors():
    label=a.get_actor_label()
    if not label.startswith(('Supplement_DockRail_','Supplement_DockEndPost_')):continue
    o,e=a.get_actor_bounds(False)
    if o.x<400 and not a.actor_has_tag('Memory'):
        rail_changes.append(dict(actor=a.get_name(),label=label,before_tags=[str(t) for t in a.tags]))
        a.tags=list(a.tags)+[unreal.Name('Memory')]
post=unreal.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001');bounds=post.get_bounds()
supports=[];k=512/(4*bounds.box_extent.z*2)
for i,x in enumerate([-375,-175,25,225,425,625,825,1025,1225]):
    for j in range(4):
        label='Repair_RailOutrigger_%d_%d'%(i,j)
        a=next((a for a in scene.get_all_level_actors() if a.get_actor_label()==label),None)
        if not a:a=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(),unreal.Rotator(roll=90))
        a.set_actor_label(label);a.set_folder_path('L1_ArtTest/21_StructureRepair')
        c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(post)
        a.set_actor_scale3d(unreal.Vector(k,k,k));o,e=a.get_actor_bounds(False);p=a.get_actor_location()
        a.set_actor_location(unreal.Vector(p.x+x-o.x,p.y+344+(j+.5)*128-o.y,p.z-2-o.z-e.z),False,False)
        a.tags=[unreal.Name(t) for t in ['L1StructureRepair','VisualOnly','NoCollision']+(['Memory'] if x<400 else [])]
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
        for slot_index,slot in enumerate(post.static_materials):
            key=str(slot.get_editor_property('imported_material_slot_name'))
            mat=unreal.load_asset('/Game/Art/L1/Supplement/Materials/Cel/MI_L1Supp_Cel_'+key);assert mat
            c.set_material(slot_index,mat)
        supports.append(a.get_name())
rail_report=OUT/'bridge-rails-refinement.json'
if not rail_report.exists():rail_report.write_text(json.dumps(dict(changed=rail_changes,supports=supports,reason='Memory-only rails no longer float across the reality bridge gap; outriggers support the existing side rails without extending walkable collision.'),indent=2),encoding='utf-8')
boats=[a for a in scene.get_all_level_actors() if a.get_actor_label().startswith('Art_Boat_')]
boxes=[a.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_bounds() for a in boats]
low=[min(getattr(b.origin,axis)-getattr(b.box_extent,axis) for b in boxes) for axis in ['x','y','z']]
high=[max(getattr(b.origin,axis)+getattr(b.box_extent,axis) for b in boxes) for axis in ['x','y','z']]
boat_k=.32;cx=(low[0]+high[0])/2;cy=(low[1]+high[1])/2
transform=unreal.Vector(500+cy*boat_k,600-cx*boat_k,3-low[2]*boat_k)
for a in boats:
    a.set_actor_scale3d(unreal.Vector(boat_k,boat_k,boat_k));a.set_actor_rotation(unreal.Rotator(yaw=90),False);a.set_actor_location(transform,False,False)
(OUT/'boat-fit-refinement.json').write_text(json.dumps(dict(uniform_scale=boat_k,reason='Fit actual inside faces of both dock rails, not merely their centreline spacing.',beached_bottom_cm=3),indent=2),encoding='utf-8')
wheel=unreal.load_asset('/Game/Art/L1/Materials/StructureRepair/MI_Wheel')
lib.set_material_instance_vector_parameter_value(wheel,'Tint',unreal.LinearColor(.52,.44,.32,1));lib.update_material_instance(wheel);assets.save_loaded_asset(wheel)
boat=unreal.load_asset('/Game/Art/L1/Materials/StructureRepair/MI_Boat')
lib.set_material_instance_vector_parameter_value(boat,'Tint',unreal.LinearColor(.82,.88,.9,1));lib.update_material_instance(boat);assets.save_loaded_asset(boat)
assert ed.save_current_level()
formal_hash=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap').read_bytes()).hexdigest()
assert formal_hash=='62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
(OUT/'detail-refinement.json').write_text(json.dumps(dict(decks=made,retired_trial_planks=retired,uv_preserved=True,rigid_alignment=True,formal_unchanged=True),indent=2),encoding='utf-8')
unreal.log('L1_STRUCTURE_DETAILS_OK')
