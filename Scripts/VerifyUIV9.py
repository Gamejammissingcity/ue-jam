"""UI v9 PIE smoke test. Run only with -WMTestUI -WMTestL3Chain and an isolated -WMSaveSlot=__... .
Uses a temporary in-memory archive fixture; never saves maps or user progress.
Checks callbacks and screenshots, not physical input or full traversal.
"""
import unreal,time,json,traceback,hashlib
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/'Artifacts/UI-v9';ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);worlds=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert '-WMTestUI' in unreal.SystemLibrary.get_command_line() and '-WMSaveSlot=__' in unreal.SystemLibrary.get_command_line(), 'Requires isolated UI test launch'
s={'phase':0,'time':time.monotonic(),'checks':[]}
def go(n):s.update(phase=n,time=time.monotonic())
def shot(w,name):unreal.SystemLibrary.execute_console_command(w,'Shot showui filename="'+(out/name).as_posix()+'.png"')
def check(v,msg):assert v,msg;s['checks'].append(msg)
def tick(_):
 try:
  t=time.monotonic()-s['time'];assert t<100,str(s['phase']);w=worlds.get_game_world();d=unreal.GameplayStatics.get_actor_of_class(w,unreal.WMDirector) if w else None;pc=unreal.GameplayStatics.get_player_controller(w,0) if w else None;h=pc.get_hud() if pc else None
  p=s['phase']
  if p==0:go(1);ed.editor_request_begin_play()
  elif p==1 and d and h and t>8:go(2);shot(w,'Title')
  elif p==2 and t>2:go(3);d.start_game()
  elif p==3 and d and h and t>3:go(4);d.call_method("Journal")
  elif p==4 and t>2:go(5);shot(w,'Notebook')
  elif p==5 and t>2:go(6);d.call_method("Journal");d.escape()
  elif p==6 and t>2:go(7);shot(w,'Pause')
  elif p==7 and t>2:go(8);h.call_method("OpenOptions")
  elif p==8 and t>2:go(9);shot(w,'Options')
  elif p==9 and t>2:
   go(10);unreal.GameplayStatics.open_level(w,'/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
  elif p==10 and d and h and t>6 and d.get_editor_property('chapter')==3:
   go(11);d.start_game();nodes=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.WMNode);n=next(a for a in nodes if str(a.get_editor_property('id'))=='ArchiveMap');n.set_editor_property('world_filter',-1);n.set_editor_property('requires_flag',unreal.Name('None'));n.set_actor_location(pc.get_controlled_pawn().get_actor_location()+unreal.Vector(0,0,140),False,True);d.use_node(n);check(h.is_archive_ui_open(),'Archive panel opens on the actual archive node');h.select_archive_route(2);h.confirm_archive_route();gi=unreal.GameplayStatics.get_game_instance(w);check(not gi.has('L3_MapPuzzleSolved'),'Missing evidence cannot solve puzzle');s['gi']=gi
  elif p==11 and t>2:
   go(12);gi=s['gi'];gi.set_state('L3_Evidence_L1',True);gi.set_state('L3_Evidence_L2',True);gi.set_state('L3_MapRead',True);h.select_archive_route(1);shot(w,'MapSelected')
  elif p==12 and t>2:go(13);h.confirm_archive_route();check(not s['gi'].has('L3_MapPuzzleSolved'),'Wrong route remains retryable')
  elif p==13 and t>2:go(14);shot(w,'MapWrong')
  elif p==14 and t>2:go(15);h.select_archive_route(2);h.confirm_archive_route();check(s['gi'].has('L3_MapPuzzleSolved'),'Correct route updates the existing game state');check(not s['gi'].has('L3_M9Active'),'Confirm does not skip the final anchor')
  elif p==15 and t>2:go(16);shot(w,'MapCorrect')
  elif p==16 and t>2:go(17);d.set_editor_property('dialogue','');d.set_editor_property('won',True)
  elif p==17 and t>2:go(18);shot(w,'Ending')
  elif p==18 and t>2:go(19);(out/'verification.json').write_text(json.dumps({'passed':True,'checks':s['checks'],'limits':['Mouse hit testing and physical keyboard navigation require manual playtest.']},ensure_ascii=False,indent=2),encoding='utf-8');ed.editor_request_end_play()
  elif p==19 and t>2:unreal.unregister_slate_post_tick_callback(s['handle']);unreal.SystemLibrary.quit_editor()
 except Exception:
  (out/'verification.json').write_text(json.dumps({'passed':False,'error':traceback.format_exc(),'phase':s['phase']},ensure_ascii=False,indent=2),encoding='utf-8');ed.editor_request_end_play();unreal.unregister_slate_post_tick_callback(s['handle']);unreal.SystemLibrary.quit_editor()
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
s['handle']=unreal.register_slate_post_tick_callback(tick);unreal.EditorPythonScripting.set_keep_python_script_alive(True)

