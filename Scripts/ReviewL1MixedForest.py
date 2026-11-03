"""Compare forest density without saving; then capture actual PIE mirror transitions."""
import hashlib
import json
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/MixedForest'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(scene.get_all_level_actors());byname={a.get_name():a for a in actors}
original=json.loads((OUT/'original-actors.json').read_text(encoding='utf-8'))
def signature(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent);p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
    return dict(position=[p.x,p.y,p.z],rotation=[q.pitch,q.yaw,q.roll],scale=[s.x,s.y,s.z],
        collision=a.get_actor_enable_collision(),tags=[str(t) for t in a.tags],hidden=a.get_editor_property('hidden'),
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',visible=c.get_editor_property('visible') if c else None,
        collision_mode=str(c.get_collision_enabled()) if c else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
diff=[name for name,expected in original.items() if signature(byname[name])!=expected]
new=[a for a in actors if a.actor_has_tag('L1MixedForest')]
assert not diff,diff
assert all(not a.get_actor_enable_collision() and a.get_component_by_class(unreal.StaticMeshComponent).get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for a in new)
formal_hash=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap').read_bytes()).hexdigest()
assert formal_hash=='62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
(OUT/'final-audit.json').write_text(json.dumps(dict(original_actors=len(original),original_actor_changes=diff,new_actors=len(new),all_new_collision_disabled=True,formal_sha256=formal_hash,pass_check=True),indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap';maphash=hashlib.sha256(mapfile.read_bytes()).hexdigest()
views=[('north_river',(650,1600,165),(2,100,0)),('waterwheel_south',(1800,-1000,165),(2,-112,0)),
       ('bridge_north',(1100,600,165),(2,118,0)),('far_bank',(-1100,600,165),(2,68,0))]
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
def show(visible):
    for a in new:
        a.set_actor_hidden_in_game(not visible)
        a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(visible,False)
def view(i):
    _,pos,rot=views[i]
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*pos),unreal.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))
show(False);view(0)
state=dict(which='before',i=0,at=time.monotonic(),wait=False,busy=False)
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
            elif state['which']=='before':show(True);view(0);state.update(which='after',i=0,wait=False,at=time.monotonic())
            else:
                assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==maphash
                unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_MIXED_FOREST_COMPARISON_OK')
                source=(ROOT/'Scripts/CaptureL1OpenValley.py').read_text(encoding='utf-8')
                source=source.replace("TGJ_L1_20261102/OpenValley","TGJ_L1_20261102/MixedForest").replace('L1_OPEN_VALLEY_RUNTIME_OK','L1_MIXED_FOREST_RUNTIME_OK')
                exec(compile(source,str(ROOT/'Scripts/CaptureL1OpenValley.py'),'exec'),{'__name__':'__main__'})
    except Exception:
        import traceback
        (OUT/'review-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.log_error(traceback.format_exc());unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
