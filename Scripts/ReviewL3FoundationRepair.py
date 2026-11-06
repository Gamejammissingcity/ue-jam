"""Read-back signatures and capture four review views; never save this inspection world."""
import ast,json,re,time,traceback
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FoundationRepair'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'audit_helpers','exec'))
before=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
actors=list(scene.get_all_level_actors());byname={a.get_name():a for a in actors}
def normalized(data):return re.sub(r'0x[0-9a-fA-F]+','ADDRESS',json.dumps(data,sort_keys=True))
changed=[name for name,value in before.items() if name not in byname or normalized(sig(byname[name]))!=normalized(value)]
assert not changed,changed[:20]
new=[a for a in actors if a.actor_has_tag('L3_FoundationRepair')]
assert len(new)==json.loads((OUT/'report.json').read_text())['new_actors']
for a in new:
    assert not a.get_actor_enable_collision(),a.get_actor_label()
    for c in a.get_components_by_class(u.StaticMeshComponent):
        assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,a.get_actor_label()
        assert all(c.get_material(i) for i in range(c.get_num_materials()))
instances=sum(c.get_instance_count() for a in new for c in a.get_components_by_class(u.InstancedStaticMeshComponent))
assert instances==json.loads((OUT/'report.json').read_text())['stone_instances'],instances
vegetation=sum(c.get_instance_count() for a in actors if a.actor_has_tag('L3_L2Environment') for c in a.get_components_by_class(u.InstancedStaticMeshComponent))
assert vegetation==17034
retired=json.loads((OUT/'report.json').read_text())['retired_visuals']
assert len(retired)==65
bylabel={a.get_actor_label():a for a in actors}
assert all(not bylabel[label].static_mesh_component.get_editor_property('visible') for label in retired)
(OUT/'readback-audit.json').write_text(json.dumps(dict(original_actors_verified=len(before),new_visuals_verified=len(new),instances_verified=instances,vegetation_instances=vegetation,old_visuals_hidden=len(retired),changed_original_gameplay=[],no_collision=True),indent=2))
views=[('01_reality_street',(5500,11200,3400),(5400,8000,400),0),('02_foundation_close',(2100,8700,260),(1800,9530,85),0),('03_memory_rooftops',(17600,6500,2600),(16300,4500,700),1),('04_reality_canal',(11500,9200,1800),(10450,6500,40),0)]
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
                u.unregister_slate_post_tick_callback(handle);u.log('L3_FOUNDATION_REVIEW_OK');u.SystemLibrary.quit_editor()
            else:setup()
    except Exception:
        (OUT/'review-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
setup();handle=u.register_slate_post_tick_callback(tick)
