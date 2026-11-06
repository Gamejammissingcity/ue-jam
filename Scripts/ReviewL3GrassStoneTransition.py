import unreal as u,json,ast,hashlib,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/GroundTransition'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary;assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());byname={a.get_name():a for a in actors};report=json.loads((O/'report.json').read_text());new=u.load_asset('/Game/Art/L3/GroundTransition/M_GrassStoneTransition');old=u.load_asset('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow')
tree=ast.parse((R/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<scene signature>','exec'))
def canonical(v):
 if isinstance(v,float):return round(v,4)
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v
before=json.loads((O/'protected-before.json').read_text());selected={x['object']:x for x in report['strips']};assert len(actors)==len(before)==report['actor_count']
for a in actors:
 now=signature(a);previous=before[a.get_name()]
 if a.get_name() in selected:
  c=a.static_mesh_component;assert c.get_material(0)==new
  data=list(c.get_editor_property('custom_primitive_data').get_editor_property('data'));assert len(data)>=4
  assert all(abs(x-y)<.02 for x,y in zip(data[:4],selected[a.get_name()]['primitive_data'])),a.get_actor_label()
  for cstate in now['components']:cstate['materials']=next(v['materials'] for v in previous['components'] if v['name']==cstate['name'])
 assert canonical(now)==canonical(previous),a.get_actor_label()
instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)};assert instances==json.loads((O/'instance-counts-before.json').read_text())
for p,h in report['protected_files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
(O/'readback.json').write_text(json.dumps(dict(original_actors_verified=len(before),changed_grass_materials=len(selected),custom_primitive_data_serialized=True,instance_counts_unchanged=True,protected_materials_and_L1_L2_maps_unchanged=True,original_geometry_collision_and_interactions_unchanged=True),indent=2))
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
views=[('01_reality_before',0,False,(3380,7350,350),(3480,7800,0)),('02_reality_after',0,True,(3380,7350,350),(3480,7800,0)),('03_reality_overview',0,True,(4400,7000,650),(4900,8000,0)),('04_memory_before',1,False,(17600,7200,380),(17700,7750,0)),('05_memory_after',1,True,(17600,7200,380),(17700,7750,0))]
def stage(i):
 _,w,on,p,t=views[i]
 for a in actors:
  wrong=a.actor_has_tag('Reality' if w==1 else 'Memory')
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w==1 else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 for row in report['strips']:byname[row['object']].static_mesh_component.set_material(0,new if on else old)
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(25 if state['i']==0 else 5):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(O/(views[state['i']][0]+'.png')));state.update(at=time.monotonic(),shot=True)
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()==report['map_sha256']
    state['phase']='done';u.unregister_slate_post_tick_callback(handle);u.log('L3_GROUND_TRANSITION_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(at=time.monotonic(),shot=False)
 except Exception:
  (O/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
