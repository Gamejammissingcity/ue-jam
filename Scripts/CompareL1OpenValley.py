"""Capture reversible before/after background states in memory; never save the map."""
import json
import hashlib
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
report=json.loads((OUT/'report.json').read_text(encoding='utf-8'))
actors={a.get_name():a for a in scene.get_all_level_actors()}
new=[a for a in actors.values() if a.actor_has_tag('L1OpenValley')]
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap'
maphash=hashlib.sha256(mapfile.read_bytes()).hexdigest()
original=json.loads((OUT/'inventory-before.json').read_text(encoding='utf-8'))
changed={rec['actor']:rec['after'] for rec in report['changed']}
audit=dict(original_actor_count=len(original),new_actor_count=len(new),mismatches=[])
for rec in original:
    a=actors[rec['name']];c=a.get_component_by_class(unreal.StaticMeshComponent);expected=changed.get(rec['name'],rec)
    q=a.get_actor_rotation();p=a.get_actor_location();s=a.get_actor_scale3d()
    actual=dict(position=[p.x,p.y,p.z],rotation=[q.pitch,q.yaw,q.roll],scale=[s.x,s.y,s.z])
    for key in actual:
        if any(abs(x-y)>.0001 for x,y in zip(actual[key],expected[key])):audit['mismatches'].append([rec['label'],key])
    checks=dict(collision=a.get_actor_enable_collision(),tags=[str(t) for t in a.tags],
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [],
        collision_mode=str(c.get_collision_enabled()) if c else '')
    for key,value in checks.items():
        if value!=rec[key]:audit['mismatches'].append([rec['label'],key])
for a in new:
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    assert not a.get_actor_enable_collision() and c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION,a.get_actor_label()
assert len(new)==15 and not audit['mismatches'],str(audit)
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
audit['formal_sha256']=hashlib.sha256(formal.read_bytes()).hexdigest()
assert audit['formal_sha256']==report['formal_sha256']
audit['pass']=True
(OUT/'final-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
views=[('north_river',(650,1600,165),(2,100,0)),('waterwheel_south',(1800,-1000,165),(2,-112,0)),
       ('bridge_north',(1100,600,165),(2,118,0)),('far_bank',(-1100,600,165),(2,68,0)),
       ('valley_overview',(0,-14000,8000),(-12,82,0))]
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
def apply(which):
    for rec in report['changed']:
        a=actors[rec['actor']];values=rec[which];rot=values['rotation']
        a.set_actor_location(unreal.Vector(*values['position']),False,False)
        a.set_actor_rotation(unreal.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]),False)
        a.set_actor_scale3d(unreal.Vector(*values['scale']))
        a.set_actor_hidden_in_game(values['hidden'])
        a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(values['visible'],False)
    for a in new:
        a.set_actor_hidden_in_game(which=='before')
        a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(which=='after',False)
def view(i):
    _,pos,rot=views[i]
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*pos),unreal.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))
apply('before');view(0)
state=dict(which='before',i=0,wait=False,at=time.monotonic(),busy=False)
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']
        if not state['wait'] and elapsed>(15 if state['i']==0 else 3):
            name='%s_%02d_%s'%(state['which'],state['i'],views[state['i']][0])
            unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
            state.update(wait=True,at=time.monotonic())
        elif state['wait'] and elapsed>2:
            i=state['i']+1
            if i<len(views):view(i);state.update(i=i,wait=False,at=time.monotonic())
            elif state['which']=='before':apply('after');view(0);state.update(which='after',i=0,wait=False,at=time.monotonic())
            else:
                assert hashlib.sha256(mapfile.read_bytes()).hexdigest()==maphash,'Comparison must not save the map'
                unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_VALLEY_COMPARISON_OK')
                if 'L1ValleyCompareAndRuntime' in unreal.SystemLibrary.get_command_line():
                    import runpy
                    runpy.run_path(str(ROOT/'Scripts/CaptureL1OpenValley.py'),run_name='__main__')
                else:unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        (OUT/'comparison-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
