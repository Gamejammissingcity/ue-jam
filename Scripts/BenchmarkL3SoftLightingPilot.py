import unreal as u,json,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SoftLightingPilot';CAP=R/'Saved/Profiling/CSV';ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
maps={'A':'/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline','B':'/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation'}
views=[('01_before_main','A',(19800,7450,420),(19250,8000,150)),('02_before_wide','A',(20100,7600,650),(19300,8450,350)),('03_after_main','B',(19800,7450,420),(19250,8000,150)),('04_after_wide','B',(20100,7600,650),(19300,8450,350))]
cases=[dict(mode=m,round=r,file='SoftLightingPilot_'+m+'_R'+str(r)+'.csv') for r,order in [(1,['A','B']),(2,['B','A'])] for m in order]
state=dict(phase='view',i=0,case=-1,mode=None,world=None,at=time.monotonic(),start=time.monotonic(),busy=False,shot=False,records=[])
def setup(mode,p=(19800,7450,420),target=(19250,8000,150)):
 if mode!=state['mode']:
  state['world']=None;assert ed.load_level(maps[mode]);state['world']=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();state['mode']=mode
 world=state['world']
 for cmd in ['r.VSync 0','t.MaxFPS 120','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','r.ScreenPercentage 100','r.GPUCsvStatsEnabled 1','r.Shadow.FilterMethod 0']:u.SystemLibrary.execute_console_command(world,cmd)
 ed.editor_set_viewport_realtime(True);p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*target)))
 state.update(at=time.monotonic(),shot=False)
def finish():
 for filename in ['campaign-hashes.json','source-asset-hashes.json']:
  assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in json.loads((O/filename).read_text()).items()),filename
 (O/'benchmark-run.json').write_text(json.dumps(dict(cases=state['records'],frames=300,context='Single offscreen Unreal Editor, 1920x1080 window, 100% screen percentage, 120fps cap; editor GPUTime includes UI. Identical corner geometry and instances, A/B/B/A order. Both use stable PCF shadows; no Lumen or volumetric fog enabled.',campaign_maps_and_shared_assets_unchanged=True),indent=2));u.SystemLibrary.execute_console_command(state['world'],'r.Shadow.FilterMethod 0');u.unregister_slate_post_tick_callback(handle);u.log('SOFT_LIGHT_BENCHMARK_OK');u.SystemLibrary.quit_editor()
def nextcase():
 state['case']+=1
 if state['case']==len(cases):finish();return
 c=cases[state['case']];setup(c['mode']);state.update(phase='warm',at=time.monotonic())
def tick(dt):
 if state['busy']:return
 state['busy']=True
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if time.monotonic()-state['start']>600:raise RuntimeError('watchdog')
  if state['phase']=='view':
   if not state['shot'] and elapsed>(25 if state['i'] in [0,2] else 4):
    u.AutomationLibrary.take_high_res_screenshot(1440,900,str(O/(views[state['i']][0]+'.png')));state.update(shot=True,at=time.monotonic())
   elif state['shot'] and elapsed>2:
    state['i']+=1
    if state['i']==len(views):nextcase()
    else:_,m,p,t=views[state['i']];setup(m,p,t)
  elif state['phase']=='warm' and elapsed>8:
   c=cases[state['case']];u.SystemLibrary.execute_console_command(state['world'],'csvprofile STARTFILE='+c['file']);u.SystemLibrary.execute_console_command(state['world'],'csvprofile FRAMES=300');state.update(phase='csv',at=time.monotonic())
  elif state['phase']=='csv':
   c=cases[state['case']];files=[p for p in CAP.rglob(c['file']) if p.stat().st_size>0 and p.stat().st_mtime>time.time()-120]
   if files and elapsed>5:state['records'].append(dict(c,path=str(files[0])));nextcase()
   elif elapsed>60:raise RuntimeError('CSV timeout '+c['file'])
 except Exception:
  (O/'preview-benchmark-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
 finally:state['busy']=False
setup('A');handle=u.register_slate_post_tick_callback(tick)
