import unreal,time,json,hashlib
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();out=r/'SourceArt/L1/TGJ_L1_20261031/SkyLighting';out.mkdir(exist_ok=True)
e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def signature(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();return (v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z)
actors=list(s.get_all_level_actors());formal=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(formal.read_bytes()).hexdigest();protected={a.get_name():signature(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode)}
for a in actors:
 if a.get_actor_label()=='Background_SkyBackdrop':a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False)
 if isinstance(a,unreal.SkyAtmosphere):s.destroy_actor(a)
 if isinstance(a,unreal.DirectionalLight) and a.get_actor_label()!='L1_SoftFill':
  c=a.get_component_by_class(unreal.DirectionalLightComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(50000);c.set_light_color(unreal.LinearColor(1,.94,.84,1));c.set_editor_property('atmosphere_sun_light',True);c.set_editor_property('atmosphere_sun_light_index',0);a.set_actor_rotation(unreal.Rotator(pitch=-35,yaw=-35,roll=0),False)
 if isinstance(a,unreal.SkyLight):
  c=a.get_component_by_class(unreal.SkyLightComponent);c.set_mobility(unreal.ComponentMobility.MOVABLE);c.set_intensity(1.2);c.set_editor_property('real_time_capture',False)
  cube=unreal.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')
  if cube:c.set_editor_property('source_type',unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);c.set_editor_property('cubemap',cube);c.set_intensity(1.5)
sky=s.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector());sky.set_actor_label('L1_Atmosphere');sky.set_folder_path('L1_ArtTest/11_SkyLighting')
fog=next((a for a in s.get_all_level_actors() if isinstance(a,unreal.ExponentialHeightFog)),None)
if not fog:fog=s.spawn_actor_from_class(unreal.ExponentialHeightFog,unreal.Vector(0,0,-100))
fc=fog.get_component_by_class(unreal.ExponentialHeightFogComponent);fc.set_editor_property('fog_density',.008);fc.set_editor_property('start_distance',3000);fc.set_editor_property('fog_inscattering_luminance',unreal.LinearColor(.32,.45,.58,1));fog.set_actor_label('L1_DistanceHaze');fog.set_folder_path('L1_ArtTest/11_SkyLighting')
fill=next((a for a in s.get_all_level_actors() if a.get_actor_label()=='L1_SoftFill'),None)
if not fill:fill=s.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector())
fill.set_actor_label('L1_SoftFill');fill.set_folder_path('L1_ArtTest/11_SkyLighting');fl=fill.get_component_by_class(unreal.DirectionalLightComponent);fl.set_mobility(unreal.ComponentMobility.MOVABLE);fl.set_intensity(12000);fl.set_light_color(unreal.LinearColor(.72,.84,1,1));fl.set_cast_shadows(False);fl.set_editor_property('atmosphere_sun_light',False);fill.set_actor_rotation(unreal.Rotator(pitch=-45,yaw=145,roll=0),False)
for a in s.get_all_level_actors():
 if isinstance(a,unreal.SkyLight):a.get_component_by_class(unreal.SkyLightComponent).recapture_sky()
# Explicitly enable both shader system and viewport rendering.
for cmd in ['r.SkyAtmosphere 1','r.Fog 1','ShowFlag.VisualizeSkyAtmosphere 0','ShowFlag.Atmosphere 1','ShowFlag.Fog 1','ShowFlag.SkyLighting 1']:unreal.SystemLibrary.execute_console_command(w,cmd)
unreal.EditorLevelLibrary.editor_set_game_view(True)
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert e.save_current_level();assert hashlib.sha256(formal.read_bytes()).hexdigest()==h
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(650,1600,165),unreal.Rotator(pitch=5,yaw=100,roll=0))
st={'start':time.monotonic(),'shot':False}
def tick(dt):
 t=time.monotonic()-st['start']
 if t>40 and not st['shot']:
  unreal.SystemLibrary.execute_console_command(w,'HighResShot 1600x900 filename="'+str(out/'player-sky.png')+'"');st['shot']=True
 if t>48:unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(tick)
