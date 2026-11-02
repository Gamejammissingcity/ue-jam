"""Repair art placement without moving gameplay collision, interaction or checkpoints."""
import hashlib
import json
import math
import shutil
import sys
import time
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve();sys.path.insert(0,str(ROOT/'Scripts'))
from L1StructureMaterials import build
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
original=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in original}
assert not any(a.actor_has_tag('L1StructureRepair') for a in original),'Repair already applied.'
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()
assert formal_hash=='62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap'
backup=OUT/'L1_ArtIntegration.before.umap'
assert not backup.exists(),'Inspect existing backup before retry.'
shutil.copy2(mapfile,backup)
def xyz(v):return [v.x,v.y,v.z]
def sig(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent);q=a.get_actor_rotation();parent=a.get_attach_parent_actor()
    return dict(position=xyz(a.get_actor_location()),rotation=[q.pitch,q.yaw,q.roll],scale=xyz(a.get_actor_scale3d()),
        hidden=a.get_editor_property('hidden'),parent=parent.get_name() if parent else None,
        tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision(),
        visible=c.get_editor_property('visible') if c else None,collision_mode=str(c.get_collision_enabled()) if c else '',
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
before={a.get_name():sig(a) for a in original}
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
report=dict(changed=[],new=[],formal_sha256=formal_hash,findings=[
    'Bridge art has 12.25-13.78 axis scale ratio; replace by uniform-scale modular planks.',
    'Existing crooked stilt-house is authored that way, not a scene scale error; replace with CC0 inn.',
    'Boat is uniformly scaled but longer than the rail opening; fit the whole assembly, retain source parts.',
    'Old channel has 2.14 axis scale ratio and missing diffuse texture; replace by dimensioned masonry.',
    'Wheel is uniformly scaled and centered; retain it and replace only its dark material.',
    'Gate slider is wider than the old frame; rebuild the fixed timber guide frame for full travel.'])
views=[('inn_front',(2650,1300,350),(1850,1500,330)),('inn_rear',(850,2200,400),(1800,1500,330)),
       ('bridge',(1500,-30,440),(150,600,40)),('boat',(1050,1100,360),(500,600,170)),
       ('sluice',(1950,-1600,480),(1250,-300,260)),('wheel',(2150,-1100,400),(1450,-600,170)),
       ('canal',(1900,-500,1600),(1150,-800,0))]
made=[]
def add(label,mesh,center,bottom,k=1,pitch=0,yaw=0,tags=(),materials=None):
    a=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(),unreal.Rotator(pitch=pitch,yaw=yaw))
    a.set_actor_label('Repair_'+label);a.set_folder_path('L1_ArtTest/21_StructureRepair')
    c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_static_mesh(mesh)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
    a.set_actor_scale3d(unreal.Vector(k,k,k));o,e=a.get_actor_bounds(False);p=a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x+center[0]-o.x,p.y+center[1]-o.y,p.z+bottom-o.z+e.z),False,False)
    for i,mat in enumerate(materials or []):c.set_material(i,mat)
    a.tags=[unreal.Name(t) for t in ['L1StructureRepair','VisualOnly','NoCollision',*tags]]
    made.append(a);return a
def imported_materials(mesh):
    result=[]
    for slot in mesh.static_materials:
        key=str(slot.get_editor_property('imported_material_slot_name'))
        mat=unreal.load_asset('/Game/Art/L1/Supplement/Materials/Cel/MI_L1Supp_Cel_'+key);assert mat,key
        result.append(mat)
    return result
def apply():
    materials=build();targets=set()
    for a in original:
        label=a.get_actor_label()
        retire=label.startswith(('Art_Inn_','Art_BridgeEastStub_','Art_BridgeWestStub_','Art_MemoryBridge_','Art_Canal_','Art_Basin_','Art_WaterFeedback_')) or label in ['Art_SluiceAssembly_1','Supplement_Inn_Foundation']
        if retire:
            c=a.get_component_by_class(unreal.StaticMeshComponent)
            assert c and not a.get_actor_enable_collision() and not a.actor_has_tag('GameplayCollisionProxy'),label
            c.set_visibility(False,False);a.set_actor_hidden_in_game(True);targets.add(a.get_name())
    # Import dimensioned modules. Geometry carries dimensions; actors stay scale (1,1,1).
    manifest=json.loads((OUT/'module-manifest.json').read_text(encoding='utf-8'))
    opts=unreal.FbxImportUI();opts.import_mesh=True;opts.import_as_skeletal=False;opts.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
    opts.automated_import_should_detect_type=False;opts.import_materials=False;opts.import_textures=False
    opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.OBJ 0')
    dest='/Game/Art/L1/Meshes/StructureRepair'
    for rec in manifest:
        path=dest+'/'+rec['name']
        if not assets.does_asset_exist(path):
            task=unreal.AssetImportTask();task.filename=str(OUT/(rec['name']+'.obj'));task.destination_path=dest;task.destination_name=rec['name']
            task.automated=True;task.save=True;task.options=opts;unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh=unreal.load_asset(path);assert mesh
        mat=materials['Water'] if rec['name'].endswith('Water') else materials['Stone']
        a=add(rec['name'],mesh,(0,0),0,tags=('Reality',) if not 'Inn' in rec['name'] else (),materials=[mat])
        # These generated vertices already contain their intended world position.
        a.set_actor_location(unreal.Vector(),False,False)
    innmesh=unreal.load_asset(dest+'/SM_CC0_Inn');assert innmesh
    inn=add('Inn',innmesh,(1920,1500),8,k=1.85,yaw=-90)
    report['inn']=dict(actor=inn.get_name(),uniform_scale=1.85,front_direction='+X',source='https://quaternius.com/packs/medievalvillage.html')
    # A service-yard fence marks the rear of the preserved building collision envelope.
    rail=unreal.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_002')
    for j in range(3):add('InnServiceFence_'+str(j),rail,(1170,1267+j*233),8,k=1.1,yaw=90,materials=imported_materials(rail))
    # Native upright loose-plank model rotated into a deck, with uniform scaling only.
    plank=unreal.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_2_001')
    post=unreal.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001')
    pb=plank.get_bounds();postb=post.get_bounds();plank_k=179/(pb.box_extent.y*2)
    plank_thickness=pb.box_extent.x*2*plank_k
    for name,start,end,rows,tags in [('East',400,1300,26,()),('West',-1300,-400,26,()),('Memory',-400,400,23,('Memory',))]:
        for i in range(rows):
            for j in range(2):
                add('Bridge_%s_%02d_%d'%(name,i,j),plank,(start+(i+.5)*(end-start)/rows,510+j*180),2-plank_thickness,
                    k=plank_k,pitch=90,tags=tags,materials=imported_materials(plank))
        beam_count=math.ceil((end-start)/95);beam_k=(end-start)/beam_count/(postb.box_extent.z*2)
        for i in range(beam_count):
            for side in [-1,1]:add('BridgeBeam_%s_%02d_%d'%(name,i,side),post,(start+(i+.5)*(end-start)/beam_count,600+side*158),-10-postb.box_extent.x*2*beam_k,
                                   k=beam_k,pitch=90,tags=tags,materials=imported_materials(post))
    # One rigid group preserves all authored boat-part relationships; the entire boat is fitted.
    boat=[a for a in original if a.get_actor_label().startswith('Art_Boat_')]
    bounds=[a.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_bounds() for a in boat]
    lo=[min(getattr(b.origin,axis)-getattr(b.box_extent,axis) for b in bounds) for axis in ['x','y','z']]
    hi=[max(getattr(b.origin,axis)+getattr(b.box_extent,axis) for b in bounds) for axis in ['x','y','z']]
    k=.35;cx=(lo[0]+hi[0])*.5;cy=(lo[1]+hi[1])*.5
    trans=unreal.Vector(500+cy*k,600-cx*k,3-lo[2]*k)
    root=scene.spawn_actor_from_class(unreal.WMBoatArtRoot,unreal.Vector(500,600,3))
    root.set_actor_label('Repair_BoatPresentation');root.set_folder_path('L1_ArtTest/21_StructureRepair')
    root.tags=[unreal.Name(t) for t in ['L1StructureRepair','VisualOnly','NoCollision']]
    root.attach_to_actor(bylabel['MooredBoat'],unreal.Name('None'),unreal.AttachmentRule.KEEP_WORLD,unreal.AttachmentRule.KEEP_WORLD,unreal.AttachmentRule.KEEP_WORLD,False)
    root.get_component_by_class(unreal.SceneComponent).set_absolute(False,False,True);root.set_actor_scale3d(unreal.Vector(1,1,1));made.append(root)
    for a in boat:
        a.set_actor_scale3d(unreal.Vector(k,k,k));a.set_actor_rotation(unreal.Rotator(yaw=90),False);a.set_actor_location(trans,False,False)
        a.attach_to_actor(root,unreal.Name('None'),unreal.AttachmentRule.KEEP_WORLD,unreal.AttachmentRule.KEEP_WORLD,unreal.AttachmentRule.KEEP_WORLD,False)
        a.get_component_by_class(unreal.StaticMeshComponent).set_material(0,materials['Boat']);targets.add(a.get_name())
    report['boat']=dict(root=root.get_name(),parts=[a.get_name() for a in boat],uniform_scale=k,beached_bottom_cm=3,released_offset_cm=[-220,0,-180])
    # Fixed timber guides enclose the existing sliding board throughout its original 300 cm travel.
    post_height=postb.box_extent.z*2*1.9
    for side in [-1,1]:
        for j in range(3):add('GatePost_%d_%d'%(side,j),post,(1250+side*195,-300),j*post_height,k=1.9,tags=('Reality',),materials=imported_materials(post))
    cap_k=452/4/(postb.box_extent.z*2)
    for j in range(4):add('GateHeader_'+str(j),post,(1024+(j+.5)*113,-300),post_height*3,k=cap_k,pitch=90,tags=('Reality',),materials=imported_materials(post))
    for a in original:
        label=a.get_actor_label();key=None
        if label.startswith('Art_Wheel'):key='Wheel'
        elif label.startswith('Art_GateControl'):key='Control'
        elif label=='Art_SluiceAssembly_2':key='Gate'
        if key:a.get_component_by_class(unreal.StaticMeshComponent).set_material(0,materials[key]);targets.add(a.get_name())
    # Existing mechanism flag controls a restrained flow strip, without changing the mechanism.
    plane=unreal.load_asset('/Engine/BasicShapes/Plane')
    flow=add('Flow',plane,(1250,-860),31,tags=('Reality','Flow'),materials=[materials['Water']])
    flow.set_actor_scale3d(unreal.Vector(1.2,9.4,1));flow.get_component_by_class(unreal.StaticMeshComponent).set_cast_shadow(False)
    # Plane dimensions are intentional, not stretching a modeled structure; offset avoids z fighting.
    unexpected=[a.get_actor_label() for a in original if a.get_name() not in targets and sig(a)!=before[a.get_name()]]
    assert not unexpected,unexpected
    for a in original:
        assert a.get_actor_enable_collision()==before[a.get_name()]['collision'],a.get_actor_label()
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        assert (str(c.get_collision_enabled()) if c else '')==before[a.get_name()]['collision_mode'],a.get_actor_label()
        if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,(unreal.WMNode,unreal.PlayerStart)):
            assert sig(a)==before[a.get_name()],a.get_actor_label()
    for a in made:assert not a.get_actor_enable_collision(),a.get_actor_label()
    report['changed']=[dict(actor=a.get_name(),label=a.get_actor_label(),before=before[a.get_name()],after=sig(a)) for a in original if a.get_name() in targets]
    report['new']=[dict(actor=a.get_name(),label=a.get_actor_label(),state=sig(a)) for a in made]
    report['unexpected_changes']=unexpected;report['original_actors']=len(original)
    report['formal_unchanged']=hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    assert report['formal_unchanged'];assert ed.save_current_level()
    (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
def view(i):
    _,p,t=views[i];p=unreal.Vector(*p);unreal.EditorLevelLibrary.set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,unreal.Vector(*t)))
state=dict(which='before',i=0,at=time.monotonic(),wait=False,busy=False);view(0)
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']
        if not state['wait'] and elapsed>(12 if state['i']==0 else 3):
            name='%s_%02d_%s'%(state['which'],state['i'],views[state['i']][0])
            unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
            state.update(wait=True,at=time.monotonic())
        elif state['wait'] and elapsed>2:
            i=state['i']+1
            if i<len(views):view(i);state.update(i=i,wait=False,at=time.monotonic())
            elif state['which']=='before':apply();view(0);state.update(which='after',i=0,wait=False,at=time.monotonic())
            else:
                unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_STRUCTURES_REPAIRED_OK');unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        (OUT/'repair-error.txt').write_text(traceback.format_exc(),encoding='utf-8');unreal.log_error(traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
