import ast,json,re,time,traceback
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveInterior'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'base_helpers','exec'))
tree=ast.parse((ROOT/'Scripts/ApplyL3ArchiveInterior.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('fullsig','norm')],type_ignores=[]),'helpers','exec'))
actors=list(scene.get_all_level_actors());byname={a.get_name():a for a in actors};bylabel={a.get_actor_label():a for a in actors}
before=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
changed=[name for name,data in before.items() if name not in byname or norm(fullsig(byname[name]))!=norm(data)]
assert not changed,changed[:20]
(OUT/"editor-signature-diff.json").write_text(json.dumps({n:{k:[before[n].get(k),fullsig(byname[n]).get(k)] for k in before[n] if norm(before[n].get(k))!=norm(fullsig(byname[n]).get(k))} for n in changed[:3]},indent=2))
report=json.loads((OUT/'report.json').read_text(encoding='utf-8'))
new=[a for a in actors if a.actor_has_tag('L3_ArchiveInterior')]
assert len(new)==report['new_actors']
assert all(not a.get_actor_enable_collision() for a in new)
for a in new:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
  assert all(c.get_material(i) and 'WorldGridMaterial' not in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
assert all(not bylabel[label].get_component_by_class(u.StaticMeshComponent).get_editor_property('visible') for label in report['hidden_visuals'])
assert all(not bylabel[label].text_render.get_editor_property('visible') for label in report['hidden_debug_text'])
remaining=[]
for a in actors:
 p=a.get_actor_location()
 if not(20200<=p.x<=23800 and 3000<=p.y<=5350 and 2100<=p.z<=3100):continue
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if c.static_mesh and c.get_editor_property('visible') and '/Engine/BasicShapes/' in c.static_mesh.get_path_name():remaining.append(a.get_actor_label())
assert set(remaining)=={'L3Art_ArchiveReturn_Water','L3Art_M9_Water','L3L2_Surface_F1_Archive'},remaining
(OUT/'readback-audit.json').write_text(json.dumps(dict(original_actors_verified=len(before),new_visuals=len(new),changed_gameplay=[],collision_unchanged=True,evidence_text_unchanged=True,visible_basic_shape_exceptions=remaining),indent=2))
views=[('01_interior_overview',(22000,3300,2540),(22000,4500,2380),1),('02_evidence_desks',(21800,3650,2450),(22000,4140,2280),1),('03_west_anchor',(20750,4280,2530),(21000,4700,2460),1),('04_mirrors',(23400,3650,2570),(23000,4080,2380),1),('05_map_display',(22000,4350,2590),(22000,5000,2350),1)]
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
