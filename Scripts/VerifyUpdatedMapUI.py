"""Capture updated archive map in EN/ZH with isolated runtime state. Never saves maps."""
import unreal,time,json,traceback
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/'Artifacts/MapLayers/Verification';out.mkdir(parents=True,exist_ok=True)
assert '-WMTestUI' in unreal.SystemLibrary.get_command_line() and '-WMSaveSlot=__' in unreal.SystemLibrary.get_command_line()
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);worlds=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
s={'at':time.monotonic(),'index':-1,'checks':[]};steps=[]
def refs():
 w=worlds.get_game_world();d=unreal.GameplayStatics.get_actor_of_class(w,unreal.WMDirector) if w else None;p=unreal.GameplayStatics.get_player_controller(w,0) if w else None
 return w,d,p,p.get_hud() if p else None
def nav(k):
 h=refs()[3];key=unreal.Key();key.set_editor_property('key_name',k);assert h.navigate_delivery_ui(key),k

def add(fn,delay=2):steps.append((fn,delay))
def capture(name):
 for lang in ['en','zh-Hans']:
  add(lambda lang=lang:refs()[3].set_ui_language(lang))
  add(lambda lang=lang:unreal.SystemLibrary.execute_console_command(refs()[0],'Shot showui filename="'+(out/(name+'_'+lang+'.png')).as_posix()+'"'))
 add(lambda:refs()[3].set_ui_language('en'))
def archive():
 w,d,p,h=refs();d.start_game();n=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.WMNode) if str(a.get_editor_property('id'))=='ArchiveMap');n.set_editor_property('world_filter',-1);n.set_editor_property('requires_flag',unreal.Name('None'));n.set_actor_location(p.get_controlled_pawn().get_actor_location()+unreal.Vector(0,0,140),False,True);d.use_node(n);assert h.is_archive_ui_open()
def check_route(index,solved):
 w,d,p,h=refs();g=unreal.GameplayStatics.get_game_instance(w)
 for flag in ['L3_Evidence_L1','L3_Evidence_L2','L3_MapRead']:g.set_state(flag,True)
 h.select_archive_route(index);h.confirm_archive_route();assert g.has_state('L3_MapPuzzleSolved')==solved
 s['checks'].append('Route '+str(index)+' solved='+str(solved))
add(archive);capture('UpdatedMap');add(lambda:check_route(0,False));add(lambda:check_route(2,True))
def tick(_):
 try:
  if not s.get('initialized'):
   if worlds.get_game_world() or time.monotonic()-s['at']<2:return
   assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');ed.editor_request_begin_play();s['initialized']=True;s['at']=time.monotonic();return
  if time.monotonic()-s['at'] < (8 if s['index']<0 else steps[s['index']][1]):return
  if not refs()[1]:return
  s['index']+=1;s['at']=time.monotonic()
  if s['index']>=len(steps):
   (out/'verification.json').write_text(json.dumps({'passed':True,'captures':2,'checks':s['checks'],'scope':'Runtime UI captures and callback navigation; not physical mouse playtest.'},indent=2));unreal.unregister_slate_post_tick_callback(s['handle']);ed.editor_request_end_play();unreal.SystemLibrary.quit_editor();return
  steps[s['index']][0]()
 except Exception:
  (out/'verification.json').write_text(json.dumps({'passed':False,'step':s['index'],'error':traceback.format_exc()},indent=2));unreal.unregister_slate_post_tick_callback(s['handle']);ed.editor_request_end_play();unreal.SystemLibrary.quit_editor()
if ed.is_in_play_in_editor():ed.editor_request_end_play()
s['handle']=unreal.register_slate_post_tick_callback(tick);unreal.EditorPythonScripting.set_keep_python_script_alive(True)
