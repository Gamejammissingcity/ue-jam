"""Open the L1 art-test background only; retain reversible edits and fixed-view evidence."""
import hashlib
import json
import shutil
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
MAP='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
MESH_DEST='/Game/Art/L1/Meshes/OpenValley'
MAT_DEST='/Game/Art/L1/Materials/OpenValley'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
lib=unreal.MaterialEditingLibrary
assert ed.load_level(MAP)
original=list(scene.get_all_level_actors())
assert not any(a.actor_has_tag('L1OpenValley') for a in original),'Already applied: inspect existing valley before rerunning.'
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()
assert formal_hash=='62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
config_hash=hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()
backup=OUT/'L1_ArtIntegration.before.umap'
if not backup.exists():shutil.copy2(ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap',backup)

def xyz(v):return [v.x,v.y,v.z]
def signature(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent);q=a.get_actor_rotation()
    return dict(position=xyz(a.get_actor_location()),rotation=[q.pitch,q.yaw,q.roll],scale=xyz(a.get_actor_scale3d()),
        hidden=a.get_editor_property('hidden'),visible=c.get_editor_property('visible') if c else None,
        collision=a.get_actor_enable_collision(),collision_mode=str(c.get_collision_enabled()) if c else '',
        tags=[str(t) for t in a.tags],mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
before={a.get_name():signature(a) for a in original}
report=dict(map=MAP,formal_sha256=formal_hash,changed=[],new=[],shots=[],geometry_is_visual_only=True,
    route_test_pending=True,river_start_cm=2250,river_end_cm=40000,mountain_layers_cm=[55000,125000])
views=[('north_river',(650,1600,165),(2,100,0)),
       ('waterwheel_south',(1800,-1000,165),(2,-112,0)),
       ('bridge_north',(1100,600,165),(2,118,0)),
       ('far_bank',(-1100,600,165),(2,68,0))]
unreal.EditorLevelLibrary.editor_set_game_view(True)
ed.editor_set_viewport_realtime(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')

def view(index):
    _,pos,rot=views[index]
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*pos),unreal.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))

def shot(name):
    unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
    report['shots'].append(name)

def apply():
    changed=set()
    for a in original:
        label=a.get_actor_label();c=a.get_component_by_class(unreal.StaticMeshComponent)
        if not c or not c.static_mesh:continue
        origin,extent=a.get_actor_bounds(False)
        hide=label.startswith(('Background_Ridge','LandscapePolish_FarRidge','TerrainRelief_EndEdge'))
        hide=hide or (label.startswith('RiverExtension_') and any(k in label for k in ['_Bank','_Water','_HiddenEnd']))
        near_rock=label.startswith('QN_Rocks_') and abs(origin.y)>2300 and abs(origin.y)<3000 and abs(origin.x)<2200 and c.get_editor_property('visible') and not a.get_editor_property('hidden')
        slope=label.startswith('NaturalBoundary_Slope') and abs(origin.y)>2300 and abs(origin.x)<2200 and c.get_editor_property('visible') and not a.get_editor_property('hidden')
        if not (hide or near_rock or slope):continue
        assert a.actor_has_tag('VisualOnly') and not a.get_actor_enable_collision(),label
        assert c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION,label
        assert not a.actor_has_tag('GameplayCollisionProxy') and not isinstance(a,unreal.WMNode)
        if hide:
            c.set_visibility(False,False);a.set_actor_hidden_in_game(True)
            reason='replace obsolete enclosing ridge / segmented river / river-end plug'
        elif near_rock:
            scale=a.get_actor_scale3d();a.set_actor_scale3d(unreal.Vector(scale.x,scale.y,scale.z*.38))
            neworigin,newextent=a.get_actor_bounds(False)
            oldpos=a.get_actor_location()
            a.set_actor_location(oldpos+unreal.Vector(origin.x*.12,0,-35-neworigin.z),False,False)
            reason='lower near end-wall rocks below eye line and widen the valley shoulder'
        else:
            scale=a.get_actor_scale3d();a.set_actor_scale3d(unreal.Vector(scale.x,scale.y,scale.z*.48))
            reason='lower matching grass shoulders at the valley mouth'
        changed.add(a.get_name())
        report['changed'].append(dict(actor=a.get_name(),label=label,reason=reason,before=before[a.get_name()],after=signature(a)))

    materials={}
    for layer,colors in [(1,[(.35,.43,.35),(.29,.37,.32),(.235,.31,.285)]),
                         (2,[(.49,.59,.585),(.445,.545,.55),(.405,.50,.515)])]:
        path=MAT_DEST+'/MI_Valley_Range_L'+str(layer)
        assert not assets.does_asset_exist(path),path
        mi=assets.duplicate_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_FarRidge',path)
        for key,color in zip(['BrightColor','MiddleColor','DarkColor'],colors):
            lib.set_material_instance_vector_parameter_value(mi,key,unreal.LinearColor(*color,1))
        for key,value in dict(TextureColorStrength=0,TextureDetailStrength=0,PaintPatchStrength=.025,
                              PaintScaleCm=2600 if layer==1 else 7000,PaintBreakup=.08,CanopyNormalBlend=0,EdgeSoftness=.025).items():
            lib.set_material_instance_scalar_parameter_value(mi,key,value)
        lib.update_material_instance(mi);assert assets.save_loaded_asset(mi);materials[layer]=mi
    grass=unreal.load_asset('/Game/Art/L1/Materials/NatureCel/MI_Ground_Meadow')
    water=next(a for a in original if a.get_actor_label()=='River').get_component_by_class(unreal.StaticMeshComponent).get_material(0)
    manifest=json.loads((OUT/'mesh-manifest.json').read_text(encoding='utf-8'))
    options=unreal.FbxImportUI();options.import_mesh=True;options.import_as_skeletal=False
    options.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;options.automated_import_should_detect_type=False
    options.import_materials=False;options.import_textures=False
    options.static_mesh_import_data.combine_meshes=True;options.static_mesh_import_data.auto_generate_collision=False
    options.static_mesh_import_data.import_mesh_lods=False
    options.static_mesh_import_data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS
    unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.OBJ 0')
    tasks=[]
    for rec in manifest['meshes']:
        assert not assets.does_asset_exist(MESH_DEST+'/'+rec['name']),rec['name']
        task=unreal.AssetImportTask();task.filename=str(OUT/rec['source']);task.destination_path=MESH_DEST
        task.destination_name=rec['name'];task.automated=True;task.save=True;task.replace_existing=False;task.options=options
        tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for rec in manifest['meshes']:
        mesh=unreal.load_asset(MESH_DEST+'/'+rec['name']);assert mesh,rec['name']
        actor=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
        label=rec['name'].replace('SM_Valley_','OpenValley_')
        actor.set_actor_label(label);actor.set_folder_path('L1_ArtTest/19_OpenValley/'+rec['kind'])
        actor.tags=[unreal.Name('L1OpenValley'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
        c=actor.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh)
        mat=materials[rec['layer']] if rec['kind']=='mountain' else (grass if rec['kind']=='bank' else water)
        c.set_material(0,mat);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_cast_shadow(False);actor.set_actor_enable_collision(False)
        report['new'].append(dict(actor=actor.get_name(),label=label,mesh=mesh.get_path_name(),material=mat.get_path_name(),kind=rec['kind'],layer=rec.get('layer'),triangles=rec['triangles']))
    unexpected=[a.get_actor_label() for a in original if a.get_name() not in changed and signature(a)!=before[a.get_name()]]
    assert not unexpected,str(unexpected)
    for a in original:
        now=signature(a)
        for key in ['collision','collision_mode','mesh','tags','materials']:
            assert now[key]==before[a.get_name()][key],(a.get_actor_label(),key)
    report['untouched_original_actors']=len(original)-len(changed)
    report['original_actor_count']=len(original)
    report['new_triangles']=manifest['total_triangles']
    report['unexpected_changes']=unexpected
    report['formal_unchanged']=hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
    report['startup_config_unchanged']=hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()==config_hash
    assert report['formal_unchanged'] and report['startup_config_unchanged']
    assert ed.save_current_level()
    (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

state=dict(phase='before',index=0,at=time.monotonic(),busy=False)
view(0)
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']
        if state['phase']=='before' and elapsed>(18 if state['index']==0 else 4):
            i=state['index'];shot('before_%02d_%s'%(i,views[i][0]))
            state.update(phase='before_wait',at=time.monotonic())
        elif state['phase']=='before_wait' and elapsed>3:
            i=state['index']+1
            if i<len(views):view(i);state.update(phase='before',index=i,at=time.monotonic())
            else:
                apply();view(0);state.update(phase='after',index=0,at=time.monotonic())
        elif state['phase']=='after' and elapsed>(25 if state['index']==0 else 4):
            i=state['index'];shot('after_%02d_%s'%(i,views[i][0]))
            state.update(phase='after_wait',at=time.monotonic())
        elif state['phase']=='after_wait' and elapsed>3:
            i=state['index']+1
            if i<len(views):view(i);state.update(phase='after',index=i,at=time.monotonic())
            else:
                (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
                unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_OPEN_VALLEY_OK')
                unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        (OUT/'error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.log_error(traceback.format_exc());unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
