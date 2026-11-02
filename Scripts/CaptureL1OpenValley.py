"""PIE-only valley QA; exercise the real mirror, without saving game or editor state."""
import hashlib
import json
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
before_hash=hashlib.sha256(formal.read_bytes()).hexdigest()
normal_saves={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Saved/SaveGames').glob('*.sav') if not p.name.startswith('__')}
views=[((650,1600,165),(2,100,0)),((1800,-1000,165),(2,-112,0)),
       ((1100,600,165),(2,118,0)),((-1100,600,165),(2,68,0))]
steps=[('runtime_00_north_reality',0,0),('runtime_01_waterwheel_reality',1,0),
       ('runtime_02_bridge_reality',2,0),('runtime_03_far_bank_reality',3,0),
       ('runtime_04_north_memory',0,1),('runtime_05_south_memory',1,1),
       ('runtime_06_north_return_reality',0,0)]
report=dict(shots=[],intermediate_filter_frames=0)
state=dict(phase='start',at=time.monotonic(),busy=False,index=0)
def position():
    _,index,_=steps[state['index']];pos,rot=views[index]
    player=state['player'];cam=state['camera'];world=state['world']
    player.set_actor_location(unreal.Vector(*pos)-cam.get_editor_property('relative_location'),False,True)
    unreal.GameplayStatics.get_player_controller(world,0).set_control_rotation(unreal.Rotator(pitch=rot[0],yaw=rot[1],roll=rot[2]))

def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']
        if state['phase']=='start' and elapsed>3:
            ed.editor_request_begin_play();state.update(phase='wait_player',at=time.monotonic())
        elif state['phase']=='wait_player' and elapsed>10:
            world=eu.get_game_world();assert world
            director=next(iter(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMDirector)))
            player=unreal.GameplayStatics.get_player_character(world,0);assert player
            director.start_game()
            player.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
            state.update(world=world,director=director,player=player,camera=player.get_component_by_class(unreal.CameraComponent),phase='capture',at=time.monotonic())
            position()
        elif state['phase']=='capture':
            position();camera=state['camera'];weight=camera.get_editor_property('post_process_blend_weight')
            if 0<weight<1:report['intermediate_filter_frames']+=1
            if elapsed>6:
                name,index,expected=steps[state['index']]
                director=state['director'];actual=director.get_editor_property('world')
                assert actual==(unreal.WMWorld.MEMORY if expected else unreal.WMWorld.REALITY),(name,str(actual))
                assert abs(weight-expected)<.001,(name,weight)
                unreal.SystemLibrary.execute_console_command(state['world'],'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
                report['shots'].append(dict(name=name,world=str(actual),weight=weight,view=index))
                state.update(phase='shot_wait',at=time.monotonic())
        elif state['phase']=='shot_wait' and elapsed>3:
            index=state['index']+1
            if index==len(steps):
                report['formal_unchanged']=hashlib.sha256(formal.read_bytes()).hexdigest()==before_hash
                report['normal_player_saves_unchanged']=normal_saves=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Saved/SaveGames').glob('*.sav') if not p.name.startswith('__')}
                assert report['formal_unchanged'] and report['normal_player_saves_unchanged']
                report['pass']=True
                (OUT/'runtime-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
                ed.editor_request_end_play();state.update(phase='done',at=time.monotonic())
            else:
                state['index']=index
                desired=steps[index][2]
                actual=state['director'].get_editor_property('world')
                if (actual==unreal.WMWorld.MEMORY)!=bool(desired):
                    mirror=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(state['world'],unreal.WMNode) if str(a.get_editor_property('id'))=='M1')
                    state['player'].set_actor_location(mirror.get_actor_location()+unreal.Vector(100,0,0),False,True)
                    state['director'].use_node(mirror)
                state.update(phase='capture',at=time.monotonic())
        elif state['phase']=='done' and elapsed>3:
            unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_OPEN_VALLEY_RUNTIME_OK');unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        report['pass']=False;report['error']=traceback.format_exc()
        (OUT/'runtime-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.log_error(traceback.format_exc());unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
