import unreal as u,json,ast,math,time,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/SignpostApply'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());byname={a.get_name():a for a in actors};bylabel={a.get_actor_label():a for a in actors};report=json.loads((OUT/'report.json').read_text())
floors=[]
for a in actors:
 if not isinstance(a,u.WML3Block) or a.get_editor_property('target') or str(a.get_editor_property('id'))=='FountainWater':continue
 c=a.get_component_by_class(u.StaticMeshComponent)
 if not c or not c.static_mesh or c.static_mesh.get_name()!='Cube':continue
 o,e=a.get_actor_bounds(False);floors.append((a,o,e,int(a.get_editor_property('world_filter'))))
grounded=0
for row in report['signs']:
 post=bylabel[row['post']];board=bylabel[row['board']];p=post.get_actor_location();s=post.get_actor_scale3d();m=post.static_mesh_component.static_mesh;b=m.get_bounds().box_extent*2;o,e=post.get_actor_bounds(False);bo,be=board.get_actor_bounds(False);world=1 if row['world']=='Memory' else 0
 candidates=[(f,fo,fe) for f,fo,fe,w in floors if w in [-1,world] and abs(p.x-fo.x)<=fe.x+2 and abs(p.y-fo.y)<=fe.y+2 and fo.z+fe.z<bo.z-be.z+5]
 if candidates:
  f,fo,fe=max(candidates,key=lambda x:x[1].z+x[2].z);ground=fo.z+fe.z;top=o.z+e.z;height=top-ground
  if height>20:
   post.set_actor_scale3d(u.Vector(s.x,s.y,height/b.z));post.set_actor_location(u.Vector(p.x,p.y,ground+height/2),False,False);row['ground_source']=f.get_name();row['ground_z']=ground;grounded+=1
assert ed.save_current_level()
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<protected signature>','exec'))
def canonical(v):
 if isinstance(v,float):return round(v,4)
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v
before=json.loads((OUT/'protected-before.json').read_text());texts=json.loads((OUT/'original-texts.json').read_text())
for name,state in before.items():assert canonical(signature(byname[name]))==canonical(state),name
for name,value in texts.items():assert str(byname[name].text_render.get_editor_property('text'))==value,name
for name in report['retired']:assert not byname[name].static_mesh_component.is_visible(),name
assert len(actors)==len(before)+94
for row in report['signs']:
 for part in ['board','post']:
  a=bylabel[row[part]];assert not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
report.update(readback_verified=True,original_text_count=len(texts),posts_grounded=grounded,map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest())
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
views=[]
for content in ['FountainLever','RouteIntel','WrongWay','CP3']:
 row=next(r for r in report['signs'] if r['text']==content);board=bylabel[row['board']];o,e=board.get_actor_bounds(False)
 distance=max(450,e.x*3);views.append((content,row['world'],(o.x+40,o.y-distance,o.z+70),(o.x,o.y,o.z)))
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage(i):
 _,w,p,t=views[i]
 for a in actors:
  tags=[str(x) for x in a.tags];wrong=('Reality' if w=='Memory' else 'Memory') in tags
  try:wrong=wrong or int(a.get_editor_property('world_filter'))==(0 if w=='Memory' else 1)
  except Exception:pass
  a.set_is_temporarily_hidden_in_editor(wrong)
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
stage(0);state=dict(i=0,at=time.monotonic(),shot=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['shot'] and elapsed>(20 if state['i']==0 else 4):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):
    assert hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()==report['map_sha256']
    (OUT/'preview.json').write_text(json.dumps(dict(views=[v[0] for v in views],map_unchanged_after_preview=True),indent=2));u.unregister_slate_post_tick_callback(handle);u.log('L3_SIGNPOST_A_D_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:stage(state['i']);state.update(at=time.monotonic(),shot=False)
 except Exception:
  (OUT/'preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
