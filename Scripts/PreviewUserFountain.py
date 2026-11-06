import unreal as u,time
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for a in sub.get_all_level_actors():
 if isinstance(a,(u.StaticMeshActor,u.PCGVolume,u.WMNode,u.WML2CloudPiece)):a.set_is_temporarily_hidden_in_editor(True)
 if a.actor_has_tag('Memory'):
  a.set_is_temporarily_hidden_in_editor(True)
  for c in a.get_components_by_class(u.LightComponent):c.set_visibility(False)
m=u.load_asset('/Game/Art/L2/UserPack/Fountain/PENQUAN');b=m.get_bounds();scale=300/(2*b.box_extent.x);a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.static_mesh_component.set_static_mesh(m);a.set_actor_scale3d(u.Vector(scale,scale,scale));c,e=a.get_actor_bounds(False);a.set_actor_location(u.Vector(-1200,850,e.z)-c,False,False)
p=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(-1200,850,-1));p.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));p.set_actor_scale3d(u.Vector(1000,1000,1));p.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm'))
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit']:u.SystemLibrary.execute_console_command(world,cmd)
u.EditorLevelLibrary.editor_set_game_view(True);state={'s':0,'at':time.monotonic()};task=None

def tick(dt):
 global task
 if time.monotonic()-state['at']<12:return
 if state['s']==0:
  pos=u.Vector(-1660,310,390);target=u.Vector(-1200,850,90);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(pos,u.MathLibrary.find_look_at_rotation(pos,target));state.update(s=1,at=time.monotonic())
 elif state['s']==1:task=u.AutomationLibrary.take_high_res_screenshot(1440,1000,'UserFountain_Preview');state.update(s=2,at=time.monotonic())
 elif time.monotonic()-state['at']>30:u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)
