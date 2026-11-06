import unreal as u,time,json
from pathlib import Path
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');sub=u.get_editor_subsystem(u.EditorActorSubsystem);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
data=json.loads((Path(u.Paths.project_dir())/'SourceArt/L2/UserPack/import.json').read_text())
for i,d in enumerate(data):
 mesh=u.load_asset(d['path']);a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.static_mesh_component.set_static_mesh(mesh);b=mesh.get_bounds();scale=160/max(b.box_extent.x*2,b.box_extent.y*2,b.box_extent.z*2);a.set_actor_scale3d(u.Vector(scale,scale,scale));center,_=a.get_actor_bounds(False);a.set_actor_location(u.Vector((i%4)*230,-12000+(i//4)*230,200)-center,False,False)
 for j in range(max(1,len(mesh.static_materials))):a.static_mesh_component.set_material(j,u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm'))
p=u.Vector(-400,-12800,1200);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(350,-11780,200)));u.EditorLevelLibrary.editor_set_game_view(True)
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit']:u.SystemLibrary.execute_console_command(world,cmd)
at=time.monotonic();done=False;positioned=False

def tick(dt):
 global done,positioned
 if time.monotonic()-at>4 and not positioned:u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(350,-11780,200)));positioned=True;return
 if time.monotonic()-at>20 and not done:u.AutomationLibrary.take_high_res_screenshot(1800,1200,'L2UserPack_Inspection');done=True;return
 if time.monotonic()-at>70:u.unregister_slate_post_tick_callback(cb);u.SystemLibrary.quit_editor()
cb=u.register_slate_post_tick_callback(tick)
