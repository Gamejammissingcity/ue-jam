import unreal as u,ast,json,re,hashlib,time,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorApply'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for filename,names in [('ApplyL3ReusableArt.py',('xyz','sig')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((ROOT/'Scripts'/filename).read_text(encoding='utf-8-sig'))
 exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),'audit_helpers','exec'))
actors=list(scene.get_all_level_actors());byname={a.get_name():a for a in actors};bylabel={a.get_actor_label():a for a in actors}
report=json.loads((OUT/'report.json').read_text(encoding='utf-8'));before=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
names={r['name'] for r in report['changed_material_actors']}
def strip(name,d):
 d=dict(d)
 if name in names:d.pop('materials',None)
 return d
changed=[name for name,d in before.items() if name not in byname or norm(strip(name,fullsig(byname[name])))!=norm(strip(name,d))]
assert not changed,changed[:20]
assert len(actors)==len(before)==report['original_actor_count']
assert len(names)==16 and all(byname[n].static_mesh_component.get_material(0).get_path_name()==report['material'] for n in names)
mirrors=[a for a in actors if isinstance(a,u.WML3Point) and a.get_editor_property('kind')==u.WMKind.MIRROR]
assert len(mirrors)==16
assert {bylabel['L3Art_'+str(a.get_editor_property('id'))+'_Water'].get_name() for a in mirrors}==names
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in report['other_maps'].items())
(OUT/'readback-audit.json').write_text(json.dumps(dict(saved_map_loaded=True,surface_count=16,original_actors_verified=len(before),changed_gameplay=[],changed_collision=[],missing_surfaces=[],only_allowed_materials_changed=True),indent=2))
u.log('L3_WATER_MATERIALS_READBACK_OK')
views=[('01_reality_M5','M5'),('02_memory_M5Return','M5Return'),('03_cloud_M8','M8'),('04_archive','ArchiveReturn')]
records={r['id']:r for r in report['changed_material_actors']}
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True)
state=dict(index=0,at=time.monotonic(),capture=False)
def setup():
 _,id=views[state['index']];r=records[id];x,y,z=r['location'];world=r['world']
 for a in actors:
  tags={str(t) for t in a.tags};wrong=('Reality' in tags and world!=0) or ('Memory' in tags and world!=1)
  try:w=a.get_editor_property('world_filter');wrong=wrong or (w in (0,1) and w!=world)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 p=u.Vector(x+260,y-390,z+300);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(x,y,z+30)))
 state.update(at=time.monotonic(),capture=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['capture'] and elapsed>(18 if state['index']==0 else 8):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['index']][0]+'.png')));state.update(capture=True,at=time.monotonic())
  elif state['capture'] and elapsed>3:
   state['index']+=1
   if state['index']==len(views):
    assert hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()==report['after_map_sha256']
    u.unregister_slate_post_tick_callback(handle);u.log('L3_WATER_MATERIALS_REVIEW_OK');u.SystemLibrary.quit_editor()
   else:setup()
 except Exception:
  (OUT/'review-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
setup();handle=u.register_slate_post_tick_callback(tick)
