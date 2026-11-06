"""Visual A/B and repeated editor GPU CSV sampling; never save the inspection world."""
import unreal as u,time,json,traceback,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype';CAP=ROOT/'Saved/Profiling/CSV'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/Tests/L3_WaterMirror_AB')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
mats={k:u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/'+v) for k,v in [('Flat','M_Baseline_Flat'),('A','M_A_Surface'),('B','M_B_SingleLayerWater'),('C','M_C_StylizedOpaque')]}
assert all(mats.values())
for cmd in ['r.VSync 0','t.MaxFPS 120','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','r.ScreenPercentage 100','r.GPUCsvStatsEnabled 1']:
 u.SystemLibrary.execute_console_command(world,cmd)
try:u.get_default_object(u.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground',False)
except Exception:pass
u.EditorLevelLibrary.editor_set_game_view(True)
ed.editor_set_viewport_realtime(True)
benchwater=[a for a in actors if a.get_actor_label().startswith('Bench_') and a.get_actor_label().endswith('_Water')]
assert len(benchwater)==16
hero=[a for a in actors if a.get_actor_label().startswith('Hero_')]
for a in actors:
 if a.get_actor_label().startswith('Bench_'):a.set_is_temporarily_hidden_in_editor(True)
mid=[]
for i in [1,2]:
 c=bylabel['Hero_'+str(i)+'_Water'].static_mesh_component
 d=c.create_dynamic_material_instance(0,mats['A' if i==1 else 'B']);d.set_scalar_parameter_value('UseFixedTime',1);d.set_scalar_parameter_value('FixedTime',0);mid.append(d)
def camera(p,t):
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
camera((0,-1250,620),(0,-650,0))
cases=[]
for r,order in enumerate([['C','B'],['B','C']],1):
 for n in [1,16]:
  for mode in order:cases.append(dict(round=r,count=n,mode=mode,file='WaterMirrorStyleSolo_'+mode+'_'+str(n)+'_R'+str(r)+'.csv'))
state=dict(phase='review',index=0,at=time.monotonic(),started=time.monotonic(),capture=False,case=-1,records=[])
views=[('01_AB_time0',(0,-1250,620),(0,-650,0)),('02_AB_time2',(0,-1250,620),(0,-650,0)),('03_A_close',(0,-950,190),(0,-650,0)),('04_B_close',(330,-950,190),(330,-650,0))]
def stage_case():
 state['case']+=1
 if state['case']==len(cases):
  state['phase']='finalizing'
  stats={}
  for key,m in mats.items():
   s=u.MaterialEditingLibrary.get_statistics(m)
   stats[key]={p:s.get_editor_property(p) for p in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers','num_vertex_texture_samples','num_pixel_texture_samples']}
  (OUT/'style-material-statistics.json').write_text(json.dumps(stats,indent=2))
  (OUT/'style-benchmark-run.json').write_text(json.dumps(dict(context='UE editor offscreen, 1920x1080 window, fixed viewport/camera, 100% screen percentage, 120fps cap, no campaign changes; not a packaged-game benchmark',frames_per_capture=300,warmup_seconds=5,cases=state['records']),indent=2))
  before=json.loads((OUT/'campaign-hashes.json').read_text())
  assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
  u.unregister_slate_post_tick_callback(handle);u.log('WATER_MIRROR_AB_BENCHMARK_OK');u.SystemLibrary.quit_editor();return
 case=cases[state['case']]
 if case['count']==1:camera((-150,200,100),(-150,200,0))
 else:camera((0,-1550,1800),(0,350,0))
 for i,a in enumerate(benchwater):
  a.set_is_temporarily_hidden_in_editor(case['count']==1 and i!=5);a.static_mesh_component.set_material(0,mats[case['mode']])
 state.update(phase='warmup',at=time.monotonic())
 u.log('WATER_BENCH_CASE '+json.dumps(case))
def tick(dt):
 try:
  ed.editor_invalidate_viewports()
  elapsed=time.monotonic()-state['at']
  if time.monotonic()-state['started']>600:raise RuntimeError('Benchmark watchdog timeout')
  if state['phase']=='review':
   delay=30 if state['index']==0 else 4
   if not state['capture'] and elapsed>delay:
    name=views[state['index']][0]
    u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(name+'.png')))
    state.update(capture=True,at=time.monotonic())
   elif state['capture'] and elapsed>3:
    state['index']+=1
    if state['index']==len(views):
     for a in hero:a.set_is_temporarily_hidden_in_editor(True)
     for a in actors:
      if a.get_actor_label().startswith('Bench_'):a.set_is_temporarily_hidden_in_editor(False)
     camera((0,-1550,1800),(0,350,0));stage_case()
    else:
     if state['index']==1:
      for d in mid:d.set_scalar_parameter_value('FixedTime',2)
     _,p,t=views[state['index']];camera(p,t);state.update(at=time.monotonic(),capture=False)
  elif state['phase']=='warmup' and elapsed>(20 if state['case']==0 else 5):
   case=cases[state['case']]
   u.SystemLibrary.execute_console_command(world,'csvprofile STARTFILE='+case['file'])
   u.SystemLibrary.execute_console_command(world,'csvprofile FRAMES=300')
   state.update(phase='capture',at=time.monotonic())
  elif state['phase']=='capture':
   case=cases[state['case']]
   files=[p for p in CAP.rglob(case['file']) if p.stat().st_mtime>time.time()-120]
   if files and files[0].stat().st_size>0 and elapsed>4:
    row=dict(case);row['path']=str(files[0]);state['records'].append(row);stage_case()
   elif elapsed>60:raise RuntimeError('CSV capture did not finish: '+case['file'])
 except Exception:
  (OUT/'style-benchmark-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
for a in hero:a.set_is_temporarily_hidden_in_editor(True)
for a in actors:
 if a.get_actor_label().startswith('Bench_'):a.set_is_temporarily_hidden_in_editor(False)
stage_case()
handle=u.register_slate_post_tick_callback(tick)
