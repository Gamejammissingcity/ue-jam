"""Read-only structural audit and close views of the current L1 art placement."""
import json
import time
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures';OUT.mkdir(parents=True,exist_ok=True)
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
def xyz(v):return [v.x,v.y,v.z]
records=[]
for a in scene.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent);q=a.get_actor_rotation();o,e=a.get_actor_bounds(False)
    parent=a.get_attach_parent_actor()
    rec=dict(name=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),position=xyz(a.get_actor_location()),
        rotation=[q.pitch,q.yaw,q.roll],scale=xyz(a.get_actor_scale3d()),origin=xyz(o),extent=xyz(e),
        parent=parent.get_name() if parent else None,tags=[str(t) for t in a.tags],hidden=a.get_editor_property('hidden'),
        collision=a.get_actor_enable_collision(),visible=c.get_editor_property('visible') if c else None,
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',collision_mode=str(c.get_collision_enabled()) if c else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
    if c:
        scale=a.get_actor_scale3d();values=[abs(v) for v in xyz(scale)]
        rec['scale_anisotropy']=max(values)/max(min(values),.000001)
        rec['component_relative_scale']=xyz(c.get_editor_property('relative_scale3d'))
        rec['absolute_scale']=c.get_editor_property('absolute_scale')
        if c.static_mesh:
            b=c.static_mesh.get_bounds();rec['native_origin']=xyz(b.origin);rec['native_extent']=xyz(b.box_extent)
    records.append(rec)
(OUT/'inventory-before.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
views=[('inn_front',(2850,2350,420),(1650,1500,370)),
       ('inn_rear',(700,900,420),(1650,1500,370)),
       ('bridge',(1800,1450,550),(200,600,0)),
       ('boat',(1150,1300,480),(500,600,160)),
       ('sluice',(2150,-1600,450),(1250,-300,180)),
       ('wheel',(2150,-1100,400),(1450,-600,170)),
       ('canal',(1900,-500,1800),(1150,-800,0))]
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
def view(i):
    _,p,t=views[i];pos=unreal.Vector(*p)
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(pos,unreal.MathLibrary.find_look_at_rotation(pos,unreal.Vector(*t)))
state=dict(i=0,wait=False,at=time.monotonic(),busy=False);view(0)
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        elapsed=time.monotonic()-state['at']
        if not state['wait'] and elapsed>(15 if state['i']==0 else 3):
            name='before_%02d_%s'%(state['i'],views[state['i']][0])
            unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/(name+'.png')).as_posix()+'"')
            state.update(wait=True,at=time.monotonic())
        elif state['wait'] and elapsed>2:
            i=state['i']+1
            if i<len(views):view(i);state.update(i=i,wait=False,at=time.monotonic())
            else:
                unreal.unregister_slate_post_tick_callback(handle);unreal.log('L1_STRUCTURE_INSPECTION_OK');unreal.SystemLibrary.quit_editor()
    except Exception:
        import traceback
        (OUT/'inspection-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
