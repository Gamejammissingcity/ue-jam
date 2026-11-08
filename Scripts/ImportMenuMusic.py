from pathlib import Path
import unreal as u
root=Path(u.Paths.project_dir())
t=u.AssetImportTask();t.filename=str(root/'SourceAudio/MenuMusic/MenuEnding.wav');t.destination_path='/Game/Audio/Music';t.destination_name='SW_MenuEnding';t.automated=True;t.save=True
tools=u.AssetToolsHelpers.get_asset_tools();tools.import_asset_tasks([t])
w=u.load_asset('/Game/Audio/Music/SW_MenuEnding');assert isinstance(w,u.SoundWave)
w.set_editor_property('looping',True);w.set_editor_property('sound_class_object',u.load_asset('/Game/Audio/Music/SC_Music'));assert u.EditorAssetLibrary.save_loaded_asset(w)
print('MENU_MUSIC_IMPORTED duration='+str(w.get_editor_property('duration'))+' looping='+str(w.get_editor_property('looping')))
