import unreal as u,json,time,traceback
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');data=json.loads((O/'import-report.json').read_text('utf8'));materials=json.loads((O/'materials.json').read_text());fallback=u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');wood=u.load_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree');rows=[];views=[]
for index,row in enumerate(data['meshes']):
 m=u.load_asset(row['path']);b=m.get_bounds();size=b.box_extent*2;k=350/max(size.x,size.y,size.z);x=80000+(index%4)*600;y=80000+(index//4)*600;a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('DeliveredSample_'+str(index));c=a.static_mesh_component;c.set_static_mesh(m);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(u.Vector(k,k,k));o,e=a.get_actor_bounds(False);a.set_actor_location(u.Vector(x-o.x,y-o.y,180-o.z),False,False)
 for i,slot in enumerate(row['slots']):
  key='Fountain' if row['kind']=='Fountain' else 'SwitchSigns' if slot['name']=='SIGN' else 'SwitchBody' if row['kind']=='Switch' else None;mat=u.load_asset(materials[key]) if key else wood if row['kind']=='Well' and '_Well.' in row['path'] else fallback;c.set_material(i,mat)
 rows.append(a)
 if row['kind']=='Fountain' or row['combined'] or row['kind'] in ['Well','Stairs']:views.append((str(index).zfill(2)+'_'+row['kind'],(x+440,y-570,400),(x,y,150)))
state=dict(i=0,at=time.monotonic(),shot=False,busy=False,start=time.monotonic());ed.editor_set_viewport_realtime(True);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.MaxFPS 60','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0']:u.SystemLibrary.execute_console_command(world,cmd)
def stage():
 name,p,t=views[state['i']];p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)));state.update(at=time.monotonic(),shot=False)
def tick(dt):
 if state['busy']:return
 state['busy']=True
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if time.monotonic()-state['start']>240:raise RuntimeError('watchdog')
  if not state['shot'] and elapsed>(18 if state['i']==0 else 3):u.AutomationLibrary.take_high_res_screenshot(1000,800,str(O/('Sample_'+views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
  elif state['shot'] and elapsed>2:
   state['i']+=1
   if state['i']==len(views):u.unregister_slate_post_tick_callback(handle);u.log('DELIVERED_ASSET_SAMPLES_OK');u.SystemLibrary.quit_editor()
   else:stage()
 except Exception:(O/'sample-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
 finally:state['busy']=False
stage();handle=u.register_slate_post_tick_callback(tick)
