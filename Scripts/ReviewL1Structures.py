"""Static placement audit and actual PIE gate/boat/wheel presentation validation."""
import hashlib
import json
import math
import time
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
actors=list(scene.get_all_level_actors());names={a.get_name():a for a in actors}
original=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
repair=json.loads((OUT/'report.json').read_text(encoding='utf-8'))
rails=json.loads((OUT/'bridge-rails-refinement.json').read_text(encoding='utf-8'))
changed={r['actor'] for r in repair['changed']}|{r['actor'] for r in rails['changed']}
def xyz(v):return [v.x,v.y,v.z]
def length(v):return math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z)
def sig(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent);q=a.get_actor_rotation();parent=a.get_attach_parent_actor()
    return dict(position=xyz(a.get_actor_location()),rotation=[q.pitch,q.yaw,q.roll],scale=xyz(a.get_actor_scale3d()),
        hidden=a.get_editor_property('hidden'),parent=parent.get_name() if parent else None,
        tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision(),
        visible=c.get_editor_property('visible') if c else None,collision_mode=str(c.get_collision_enabled()) if c else '',
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
unexpected=[]
for name,before in original.items():
    a=names[name];after=sig(a)
    if name not in changed and before!=after:unexpected.append(a.get_actor_label())
    assert before['collision']==after['collision'] and before['collision_mode']==after['collision_mode'],a.get_actor_label()
    if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,(unreal.WMNode,unreal.PlayerStart)):assert before==after,a.get_actor_label()
assert not unexpected,unexpected
nonuniform=[]
for a in actors:
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh or not c.get_editor_property('visible') or a.get_editor_property('hidden'):continue
    if not (a.get_actor_label().startswith('Art_') or a.actor_has_tag('L1StructureRepair')):continue
    if c.static_mesh.get_path_name().startswith('/Engine/'):continue
    scale=xyz(a.get_actor_scale3d())
    if min(scale)<=0 or max(scale)/min(scale)>1.001:nonuniform.append(dict(label=a.get_actor_label(),scale=scale))
assert not nonuniform,nonuniform
for a in actors:
    if a.actor_has_tag('L1StructureRepair'):assert not a.get_actor_enable_collision(),a.get_actor_label()
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest();assert formal_hash==repair['formal_sha256']
(OUT/'final-audit.json').write_text(json.dumps(dict(original_actor_count=len(original),declared_original_changes=len(changed),untouched_original_actors=len(original)-len(changed),unexpected_changes=unexpected,visible_repaired_imports_nonuniform=nonuniform,all_original_collision_unchanged=True,formal_sha256=formal_hash,pass_check=True),indent=2),encoding='utf-8')
normal_saves={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Saved/SaveGames').glob('*.sav') if not p.name.startswith('__')}
views=[('inn_front',(3050,950,450),(1920,1500,320)),('inn_rear',(850,2250,400),(1800,1500,330)),
       ('bridge',(1500,-30,440),(150,600,40)),('boat',(1050,1100,360),(500,600,160)),
       ('sluice',(2150,-1700,500),(1250,-300,310)),('wheel',(2150,-1100,400),(1450,-600,170)),
       ('canal',(1900,-500,1600),(1150,-800,0))]
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
def editor_view(i):
    _,p,t=views[i];p=unreal.Vector(*p);unreal.EditorLevelLibrary.set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,unreal.Vector(*t)))
report=dict(shots=[],max_boat_part_error_cm=0,max_gate_travel_error_cm=0,max_wheel_pivot_error_cm=0,launch_samples=0,filter_weights=[])
state=dict(phase='editor_shot',i=0,at=time.monotonic(),busy=False);editor_view(0)
def advance(phase):state.update(phase=phase,at=time.monotonic())
def shot(name,world=None):
    unreal.SystemLibrary.execute_console_command(world or eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
    report['shots'].append(name)
def camera(p,t):
    p=unreal.Vector(*p) if isinstance(p,tuple) else p;t=unreal.Vector(*t) if isinstance(t,tuple) else t
    state['camera_view']=(p,t)
def position_camera():
    p,t=state['camera_view'];player=state['player'];cam=state['cam']
    player.set_actor_location(p-cam.get_editor_property('relative_location'),False,True)
    unreal.GameplayStatics.get_player_controller(state['world'],0).set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p,t))
def use_mirror():
    m=state['nodes']['M1'];state['player'].set_actor_location(m.get_actor_location()+unreal.Vector(100,0,0),False,True)
    state['director'].use_node(m)
def sample():
    d=state['director'];p=d.get_mechanism_progress();objects=state['objects'];proxy=objects['MooredBoat']
    delta=proxy.get_actor_location()-state['proxy_start']+unreal.Vector(-220,0,-180)*p
    for a in state['parts']:
        error=length((a.get_actor_location()-state['part_start'][a.get_name()])-delta)
        report['max_boat_part_error_cm']=max(report['max_boat_part_error_cm'],error)
        s=xyz(a.get_actor_scale3d());assert max(abs(v-.32) for v in s)<.001,(a.get_actor_label(),s)
    slider=objects['Art_SluiceAssembly_2'];gate_delta=slider.get_actor_location()-state['slider_start']
    report['max_gate_travel_error_cm']=max(report['max_gate_travel_error_cm'],length(gate_delta-unreal.Vector(0,0,300*p)))
    rotor=objects['Art_WheelRotor_1'];origin,_=rotor.get_actor_bounds(False)
    report['max_wheel_pivot_error_cm']=max(report['max_wheel_pivot_error_cm'],length(origin-objects['WaterWheel'].get_actor_location()))
    for a in state['fixed']:
        assert length(a.get_actor_location()-state['fixed_start'][a.get_name()])<.01,a.get_actor_label()
    report['launch_samples']+=1
    return p
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at'];phase=state['phase']
        if phase=='editor_shot' and elapsed>(12 if state['i']==0 else 3):
            shot('final_%02d_%s'%(state['i'],views[state['i']][0]));advance('editor_wait')
        elif phase=='editor_wait' and elapsed>2:
            i=state['i']+1
            if i<len(views):state['i']=i;editor_view(i);advance('editor_shot')
            else:ed.editor_request_begin_play();advance('pie_wait')
        elif phase=='pie_wait' and elapsed>10:
            world=eu.get_game_world();assert world
            objects={a.get_actor_label():a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor)}
            d=next(iter(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMDirector)))
            player=unreal.GameplayStatics.get_player_character(world,0);assert player;d.start_game()
            player.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
            nodes={str(a.get_editor_property('id')):a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.WMNode)}
            parts=[a for l,a in objects.items() if l.startswith('Art_Boat_')]
            fixed=[a for l,a in objects.items() if l.startswith(('Repair_GatePost_','Repair_GateHeader_','Art_WheelFrame_'))]
            state.update(world=world,director=d,player=player,cam=player.get_component_by_class(unreal.CameraComponent),objects=objects,nodes=nodes,parts=parts,fixed=fixed,
                proxy_start=objects['MooredBoat'].get_actor_location(),part_start={a.get_name():a.get_actor_location() for a in parts},
                slider_start=objects['Art_SluiceAssembly_2'].get_actor_location(),fixed_start={a.get_name():a.get_actor_location() for a in fixed})
            camera((1500,-30,440),(150,600,40));advance('reality_bridge')
        elif phase=='reality_bridge':
            position_camera()
            if elapsed>3:
                assert state['objects']['Repair_FinalDeck_Memory'].get_editor_property('hidden')
                shot('runtime_00_reality_broken_bridge',state['world']);report['filter_weights'].append(state['cam'].get_editor_property('post_process_blend_weight'));advance('reality_shot_wait')
        elif phase=='reality_shot_wait' and elapsed>2:use_mirror();advance('memory_wait')
        elif phase=='memory_wait' and elapsed>3:
            assert state['director'].get_editor_property('world')==unreal.WMWorld.MEMORY
            camera((1500,-30,440),(150,600,40));advance('memory_bridge')
        elif phase=='memory_bridge':
            position_camera()
            if elapsed>3:
                assert not state['objects']['Repair_FinalDeck_Memory'].get_editor_property('hidden')
                shot('runtime_01_memory_complete_bridge',state['world']);report['filter_weights'].append(state['cam'].get_editor_property('post_process_blend_weight'));advance('memory_shot_wait')
        elif phase=='memory_shot_wait' and elapsed>2:
            observer=next(a for a in state['nodes'].values() if str(a.get_editor_property('sets_flag'))=='bL1BridgeObserved')
            state['player'].set_actor_location(observer.get_actor_location(),False,True);advance('observe_wait')
        elif phase=='observe_wait' and elapsed>2:
            gs=unreal.GameplayStatics.get_game_instance(state['world']);assert gs.has('bL1BridgeObserved')
            use_mirror();advance('return_wait')
        elif phase=='return_wait' and elapsed>3:
            gs=unreal.GameplayStatics.get_game_instance(state['world']);assert gs.has('bL1ReturnedForGate')
            camera((2150,-1700,500),(1250,-300,310));advance('gate_closed')
        elif phase=='gate_closed':
            position_camera()
            if elapsed>3:
                shot('runtime_02_gate_closed',state['world']);advance('gate_closed_wait')
        elif phase=='gate_closed_wait' and elapsed>2:
            gate=state['nodes']['GateL1'];state['player'].set_actor_location(gate.get_actor_location()+unreal.Vector(100,0,0),False,True)
            state['director'].use_node(gate);assert unreal.GameplayStatics.get_game_instance(state['world']).has('bL1GateOpened')
            state['mid_shot']=False;advance('launch')
        elif phase=='launch':
            p=sample();hull=state['objects']['Art_Boat_1'];o,_=hull.get_actor_bounds(False)
            camera((1300,1000,500),o);position_camera()
            if p>.42 and not state['mid_shot']:
                shot('runtime_03_launch_mid',state['world']);state['mid_shot']=True
            if p>=1:
                assert report['max_boat_part_error_cm']<1,report
                assert report['max_gate_travel_error_cm']<1,report
                assert report['max_wheel_pivot_error_cm']<1,report
                assert not state['objects']['MooredBoat'].get_actor_enable_collision()
                o,e=hull.get_actor_bounds(False)
                assert -200<o.z-e.z<-125<o.z+e.z,(o,e)
                assert o.x-e.x>=-400 and o.x+e.x<=400,(o,e)
                slider_o,slider_e=state['objects']['Art_SluiceAssembly_2'].get_actor_bounds(False)
                header_o,header_e=state['objects']['Repair_GateHeader_0'].get_actor_bounds(False)
                assert slider_o.z+slider_e.z<header_o.z-header_e.z
                report['boat_hull_bottom_cm']=o.z-e.z;report['boat_in_river']=True
                report['gate_header_clearance_cm']=header_o.z-header_e.z-slider_o.z-slider_e.z
                camera((950,-1950,300),o);advance('released')
            elif elapsed>15:raise AssertionError('Gate mechanism did not complete')
        elif phase=='released':
            position_camera();sample()
            if elapsed>4:shot('runtime_04_boat_afloat',state['world']);advance('released_wait')
        elif phase=='released_wait' and elapsed>2:
            camera((2150,-1700,500),(1250,-300,310));advance('gate_open')
        elif phase=='gate_open':
            position_camera();sample()
            if elapsed>3:shot('runtime_05_gate_open',state['world']);advance('gate_open_wait')
        elif phase=='gate_open_wait' and elapsed>2:use_mirror();advance('final_memory_wait')
        elif phase=='final_memory_wait' and elapsed>3:
            camera((1500,-30,440),(150,600,40));advance('final_memory')
        elif phase=='final_memory':
            position_camera();sample()
            if elapsed>3:shot('runtime_06_memory_bridge_clear',state['world']);advance('final_memory_shot_wait')
        elif phase=='final_memory_shot_wait' and elapsed>2:use_mirror();advance('final_reality_wait')
        elif phase=='final_reality_wait' and elapsed>3:
            sample();report['filter_weights'].append(state['cam'].get_editor_property('post_process_blend_weight'))
            assert report['filter_weights']==[0,1,0],report['filter_weights']
            report['normal_saves_unchanged']=normal_saves=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Saved/SaveGames').glob('*.sav') if not p.name.startswith('__')}
            report['formal_unchanged']=hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
            assert report['normal_saves_unchanged'] and report['formal_unchanged']
            report['pass']=True;(OUT/'runtime-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            ed.editor_request_end_play();advance('done')
        elif phase=='done' and elapsed>3:
            unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_STRUCTURES_RUNTIME_OK');unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        report['pass']=False;report['error']=traceback.format_exc();(OUT/'runtime-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.log_error(traceback.format_exc());unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
