import ast,json,re,time,traceback
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/"SourceArt/L3/ArchiveClosure"
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level("/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze")
actors=list(scene.get_all_level_actors())
views=[('01_exterior_front',(24800,1300,4700),(22000,4200,3100),1),('02_exterior_back',(19200,6900,4400),(22000,4200,3100),1),('03_interior_ceiling',(22000,3700,2450),(22000,4950,2900),1),('04_side_door',(19400,3900,2600),(21000,4200,2600),1)]
u.EditorLevelLibrary.editor_set_game_view(True)
state=dict(index=0,at=time.monotonic(),capture=False)
def setup():
    name,p,target,world=views[state['index']]
    for a in actors:
        tags={str(t) for t in a.tags};wrong=('Reality' in tags and world!=0) or ('Memory' in tags and world!=1)
        try:w=a.get_editor_property('world_filter');wrong=wrong or (w in (0,1) and w!=world)
        except Exception:pass
        a.set_is_temporarily_hidden_in_editor(wrong)
    p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)))
    state.update(at=time.monotonic(),capture=False)
def tick(dt):
    try:
        elapsed=time.monotonic()-state['at']
        if not state['capture'] and elapsed>18:
            name=views[state['index']][0]
            u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(name+'.png')))
            state.update(capture=True,at=time.monotonic())
        elif state['capture'] and elapsed>4:
            state['index']+=1
            if state['index']==len(views):
                u.unregister_slate_post_tick_callback(handle);u.log('L3_ARCHIVE_REUSE_REVIEW_OK');u.SystemLibrary.quit_editor()
            else:setup()
    except Exception:
        (OUT/'review-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
setup();handle=u.register_slate_post_tick_callback(tick)
