"""Additional unobstructed review viewpoints; gameplay evidence is in ReviewL1Structures.py."""
import time
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
p=unreal.Vector(2750,800,450);unreal.EditorLevelLibrary.set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,unreal.Vector(1920,1500,320)))
state=dict(phase=0,at=time.monotonic(),busy=False)
def next_phase(p):state.update(phase=p,at=time.monotonic())
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at'];phase=state['phase']
        if phase==0 and elapsed>15:
            unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/'overview_inn.png').as_posix()+'"');next_phase(1)
        elif phase==1 and elapsed>3:ed.editor_request_begin_play();next_phase(2)
        elif phase==2 and elapsed>8:
            world=eu.get_game_world();d=next(iter(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMDirector)));d.start_game()
            gs=unreal.GameplayStatics.get_game_instance(world);gs.set(unreal.Name('bL1BridgeObserved'));gs.set(unreal.Name('bL1ReturnedForGate'))
            player=unreal.GameplayStatics.get_player_character(world,0);player.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
            gate=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMNode) if str(a.get_editor_property('id'))=='GateL1')
            player.set_actor_location(gate.get_actor_location()+unreal.Vector(100,0,0),False,True);d.use_node(gate)
            state.update(world=world,player=player,director=d);next_phase(3)
        elif phase==3 and elapsed>5:
            assert state['director'].get_mechanism_progress()==1
            camera=state['player'].get_component_by_class(unreal.CameraComponent)
            p=unreal.Vector(0,-1850,240);target=unreal.Vector(280,-1100,-90)
            state['player'].set_actor_location(p-camera.get_editor_property('relative_location'),False,True)
            unreal.GameplayStatics.get_player_controller(state['world'],0).set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p,target))
            if elapsed>9:
                unreal.SystemLibrary.execute_console_command(state['world'],'HighResShot 1600x900 filename="'+(OUT/'overview_boat_afloat.png').as_posix()+'"');next_phase(4)
        elif phase==4 and elapsed>3:ed.editor_request_end_play();next_phase(5)
        elif phase==5 and elapsed>3:
            unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_STRUCTURE_HEROES_OK');unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        (OUT/'hero-error.txt').write_text(traceback.format_exc(),encoding='utf-8');unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
