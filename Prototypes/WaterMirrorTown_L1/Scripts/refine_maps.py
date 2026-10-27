import unreal as u
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for ch,name in [(1,'L1_BrokenBridge'),(2,'L2_Apothecary'),(3,'L3_MemoryMaze')]:
    levels.load_level(f'/Game/WaterMirrorTown/Levels/L{ch}/{name}')
    for a in actors.get_all_level_actors():
        if 'NoCollision' in [str(t) for t in a.tags]:
            a.set_actor_enable_collision(False)
            if isinstance(a,u.StaticMeshActor):a.static_mesh_component.set_collision_profile_name('NoCollision')
        if isinstance(a,u.DirectionalLight):a.light_component.set_mobility(u.ComponentMobility.MOVABLE)
        if isinstance(a,u.SkyLight):a.light_component.set_mobility(u.ComponentMobility.MOVABLE)
        if isinstance(a,u.PostProcessVolume):
            s=a.get_editor_property('settings')
            s.set_editor_property('override_auto_exposure_method',True)
            s.set_editor_property('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL)
            s.set_editor_property('override_auto_exposure_apply_physical_camera_exposure',True)
            s.set_editor_property('auto_exposure_apply_physical_camera_exposure',False)
            s.set_editor_property('auto_exposure_bias',-12)
            a.set_editor_property('settings',s)
    assert levels.save_current_level()
print('WM_MAP_REFINEMENT_COMPLETE')
