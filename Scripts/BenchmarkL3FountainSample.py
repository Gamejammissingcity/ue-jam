import unreal as u,time,json,traceback,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainPrototype';CAP=ROOT/'Saved/Profiling/CSV'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/Tests/L3_Fountain_AB')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();actors=list(sc.get_all_level_actors())

# Correct proxy rim geometry before reviewing the water; this saves only the test map.
for a in actors:
 label=a.get_actor_label()
 if 'Rim' in label and label.startswith('F'):
  k=int(label.split('Rim')[-1]);a.set_actor_rotation(u.Rotator(pitch=0,yaw=k*15+90,roll=0),False)
  if '_BaseRim' in label:
   p=a.get_actor_location();p.z=60;a.set_actor_location(p,False,False)
   s=a.get_actor_scale3d();s.z=.9;a.set_actor_scale3d(s)
for a in actors:
 if isinstance(a,u.DirectionalLight):a.set_actor_rotation(u.Rotator(pitch=-55,yaw=-25,roll=0),False)
assert ed.save_current_level()

stats={}
for name in ['M_FountainFlow','M_ImpactRipple']:
 s=u.MaterialEditingLibrary.get_statistics(u.load_asset('/Game/Art/L3/FountainPrototype/Materials/'+name))
 stats[name]={p:s.get_editor_property(p) for p in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']}
(OUT/'material-statistics.json').write_text(json.dumps(stats,indent=2))
mids={}
for a in actors:
 label=a.get_actor_label()
 if label.startswith('F') and any(t in label for t in ['Jet','Fall','Spray','Ripple','Pool']):
  mids[label]=a.static_mesh_component.create_dynamic_material_instance(0,a.static_mesh_component.get_material(0))
  mids[label].set_scalar_parameter_value('UseFixedTime',1)
def camera(p,t):
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
def configure(count,mode,rise=0,tm=1):
 for a in actors:
  label=a.get_actor_label()
  if not(label.startswith('F') and '_' in label):continue
  visible=int(label[1:label.index('_')])<count
  effect=any(t in label for t in ['Jet','Fall','Ripple','Spray'])
  visible=visible and (not effect or mode!='Base') and ('Spray' not in label or mode=='Plus')
  a.set_is_temporarily_hidden_in_editor(not visible)
  if label in mids:
   d=mids[label];d.set_scalar_parameter_value('FixedTime',tm)
   if 'FallLower' in label:d.set_scalar_parameter_value('WaterRiseCm',70*rise)
  if label.endswith('PoolBase'):p=a.get_actor_location();p.z=20+70*rise;a.set_actor_location(p,False,False)
  if 'RippleBase' in label or label.endswith('Spray'):
   p=a.get_actor_location();p.z=(21.5 if 'Ripple' in label else 0)+70*rise;a.set_actor_location(p,False,False)
for cmd in ['r.VSync 0','t.MaxFPS 120','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','r.ScreenPercentage 100','r.GPUCsvStatsEnabled 1']:u.SystemLibrary.execute_console_command(world,cmd)
ed.editor_set_game_view(True);ed.editor_set_viewport_realtime(True)
camera((950,-1100,820),(0,0,210));configure(1,'Plus')
views=[('01_full_fountain','Plus',0,1,(950,-1100,820),(0,0,210)),('02_falls_close','Plus',0,1,(510,-630,420),(0,0,180)),('03_water_rising','Plus',.5,1.5,(700,-850,650),(0,0,170)),('04_water_full','Plus',1,3,(700,-850,650),(0,0,170)),('05_stopped','Base',0,0,(950,-1100,820),(0,0,210)),('06_ripples','Lite',0,1.8,(490,-420,290),(160,-120,20))]
cases=[dict(round=r,count=n,mode=m,file='FountainV3_'+m+'_'+str(n)+'_R'+str(r)+'.csv') for r,order in [(1,['Base','Lite','Plus']),(2,['Plus','Lite','Base'])] for n in [1,4] for m in order]
state=dict(phase='view',i=0,at=time.monotonic(),started=time.monotonic(),shot=False,case=-1,records=[])
def stage():
 state['case']+=1
 if state['case']==len(cases):
  state['phase']='done'
  protected=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
  (OUT/'benchmark-run.json').write_text(json.dumps(dict(cases=state['records'],campaign_maps_unchanged=True,context='Single UE editor, offscreen 1920x1080 window, 100% screen percentage, fixed view, 120fps cap; editor GPUTime includes UI, not packaged-game timing',frames=300),indent=2))
  u.unregister_slate_post_tick_callback(handle);u.log('FOUNTAIN_BENCHMARK_OK');u.SystemLibrary.quit_editor();return
 c=cases[state['case']];configure(c['count'],c['mode'])
 camera((950,-1100,820),(0,0,210)) if c['count']==1 else camera((2100,-2300,2100),(500,500,170))
 state.update(phase='warm',at=time.monotonic())
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if time.monotonic()-state['started']>600:raise RuntimeError('watchdog')
  if state['phase']=='view':
   if not state['shot'] and elapsed>(25 if state['i']==0 else 4):
    u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
   elif state['shot'] and elapsed>2:
    state['i']+=1
    if state['i']==len(views):stage()
    else:
     _,mode,rise,tm,p,t=views[state['i']];configure(1,mode,rise,tm);camera(p,t);state.update(shot=False,at=time.monotonic())
  elif state['phase']=='warm' and elapsed>(15 if state['case']==0 else 5):
   c=cases[state['case']];u.SystemLibrary.execute_console_command(world,'csvprofile STARTFILE='+c['file']);u.SystemLibrary.execute_console_command(world,'csvprofile FRAMES=300');state.update(phase='csv',at=time.monotonic())
  elif state['phase']=='csv':
   c=cases[state['case']];files=[p for p in CAP.rglob(c['file']) if p.stat().st_size>0 and p.stat().st_mtime>time.time()-180]
   if files and elapsed>4:
    state['records'].append(dict(c,path=str(files[0])));stage()
   elif elapsed>60:raise RuntimeError('CSV timeout')
 except Exception:
  (OUT/'benchmark-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
