"""Capture delivered UI pages in EN/ZH with isolated runtime state. Never saves maps."""
import unreal,time,json,traceback,re
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/('Artifacts/UI-v9-Restore/HUD' if '-WMTestHUDOnly' in unreal.SystemLibrary.get_command_line() else 'Artifacts/UI-v9-Restore/Final');out.mkdir(parents=True,exist_ok=True)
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
def talk():
 w,d,p,h=refs();n=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.WMNode) if str(a.get_editor_property('id'))=='Owner');n.set_actor_location(p.get_controlled_pawn().get_actor_location()+unreal.Vector(0,0,140),False,True);d.use_node(n)
def pause():
 d=refs()[1];d.close_dialogue(False);d.escape()
def journal():
 d=refs()[1];d.escape();d.call_method('Journal')
def select_save():
 for i in range(3):nav('Down')
 nav('Enter')
def check_slots():
 name=re.search(r'-WMSaveSlot=([^ ]+)',unreal.SystemLibrary.get_command_line()).group(1)
 for slot in [name,name+'_Slot2']:
  assert unreal.GameplayStatics.does_save_game_exist(slot,0),slot
  save=unreal.GameplayStatics.load_game_from_slot(slot,0)
  assert save and save.get_class().get_name()=='WMProgressSave'
  data=(root/'Saved/SaveGames'/(slot+'.sav')).read_bytes()
  assert b'SavedAt' in data and b'PlayedSeconds' in data,slot
 s['checks'].append('Two independent slots saved and deserialized with metadata')
def archive():
 w,d,p,h=refs();d.start_game();n=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.WMNode) if str(a.get_editor_property('id'))=='ArchiveMap');n.set_editor_property('world_filter',-1);n.set_editor_property('requires_flag',unreal.Name('None'));n.set_actor_location(p.get_controlled_pawn().get_actor_location()+unreal.Vector(0,0,140),False,True);d.use_node(n);assert h.is_archive_ui_open()
def ending():
 d=refs()[1];d.close_dialogue(False);d.set_editor_property('won',True)
capture('Title');add(lambda:refs()[1].start_game(),6);add(talk);capture('Dialogue');add(pause);capture('Pause');add(lambda:refs()[3].call_method('OpenOptions'));capture('Options');add(lambda:refs()[3].call_method('CloseLayoutPage'));add(select_save);capture('Save');add(lambda:nav('Enter'));add(lambda:nav('Down'));add(lambda:nav('Enter'));add(check_slots);add(lambda:refs()[3].call_method('CloseLayoutPage'));add(journal);capture('Notebook');add(lambda:nav('E'));capture('People');add(lambda:refs()[3].call_method('OpenHistory'));capture('History');add(lambda:unreal.GameplayStatics.open_level(refs()[0],'/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze'),10);add(archive);capture('MapPuzzle');add(ending);capture('Ending')
def prepare_ability():
 w,d,p,h=refs();assert d.get_editor_property('chapter')==2
 assert unreal.GameplayStatics.get_actor_of_class(w,unreal.WML2CloudDirector)
 d.set_editor_property('world',unreal.WMWorld.MEMORY)
 s['checks'].append('Ability HUD fixture uses actual L2 cloud director in memory world')
if '-WMTestHUDOnly' in unreal.SystemLibrary.get_command_line():
 steps.clear();add(lambda:refs()[1].start_game(),6);add(talk);add(lambda:refs()[1].close_dialogue(False));capture('InteractionHUD');add(lambda:unreal.GameplayStatics.get_game_instance(refs()[0]).set_state('L3_ChainFixture',True));add(lambda:unreal.GameplayStatics.open_level(refs()[0],'/Game/WaterMirrorTown/Levels/L2/L2_Apothecary'),10);add(lambda:refs()[1].start_game());add(prepare_ability);capture('AbilityHUD')
def tick(_):
 try:
  if not s.get('initialized'):
   if worlds.get_game_world() or time.monotonic()-s['at']<2:return
   assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');ed.editor_request_begin_play();s['initialized']=True;s['at']=time.monotonic();return
  if time.monotonic()-s['at'] < (8 if s['index']<0 else steps[s['index']][1]):return
  if not refs()[1]:return
  s['index']+=1;s['at']=time.monotonic()
  if s['index']>=len(steps):
   (out/'verification.json').write_text(json.dumps({'passed':True,'captures':4 if '-WMTestHUDOnly' in unreal.SystemLibrary.get_command_line() else 20,'checks':s['checks'],'scope':'Runtime UI captures and callback navigation; not physical mouse playtest.'},indent=2));unreal.unregister_slate_post_tick_callback(s['handle']);ed.editor_request_end_play();unreal.SystemLibrary.quit_editor();return
  steps[s['index']][0]()
 except Exception:
  (out/'verification.json').write_text(json.dumps({'passed':False,'step':s['index'],'error':traceback.format_exc()},indent=2));unreal.unregister_slate_post_tick_callback(s['handle']);ed.editor_request_end_play();unreal.SystemLibrary.quit_editor()
if ed.is_in_play_in_editor():ed.editor_request_end_play()
s['handle']=unreal.register_slate_post_tick_callback(tick);unreal.EditorPythonScripting.set_keep_python_script_alive(True)
