import unreal as u
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge')
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,u.PlayerStart):
        a.set_actor_rotation(u.Rotator(pitch=0,yaw=-90,roll=0),False)
        print('FIXED_PLAYER_START',a.get_actor_rotation())
    if isinstance(a,u.WMDirector):a.set_editor_property('standalone_preview',True)
assert ls.save_current_level()
print('L1_CAMERA_MAP_FIX_SAVED')

