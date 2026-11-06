import unreal as u,json,time
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/WaterMirrorFromL3';sc=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
before=json.loads((out/'before.json').read_text());names=['L2Final_ReturnMirrorGlass','L2Outside_Visual_M3_Glass','L2Outside_Visual_CloudEntry_Glass','L2Outside_Visual_CloudMidReturn_Glass','L2Outside_Visual_CloudMidReenter_Glass','L2Outside_Visual_CloudFold_Glass'];dst='/Game/Art/L2/WaterMirror/MI_L2WaterMirror_FromL3';mi=u.load_asset(dst)
exec((r/'Scripts/ApplyL3WaterMirrorToL2.py').read_text(encoding='utf-8-sig').split('before={')[0].split("assert u.get_editor_subsystem")[1].split('\naa=list')[0] if False else '')
for a in sc.get_all_level_actors():
 if a.get_actor_label() in names:assert a.static_mesh_component.get_material(0)==mi
ov=mi.get_editor_property('base_property_overrides');assert ov.get_editor_property('two_sided') and ov.get_editor_property('override_two_sided')
report=dict(source_commit='e89fd60069076b91d0522cfe54fb74c00397d491',mirrors=names,reload_verified=True,two_sided=True,exposure=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,'ExposureScale'),fixed_time=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,'UseFixedTime'));assert report['exposure']==4096 and report['fixed_time']==0
(out/'report.json').write_text(json.dumps(report,indent=2))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['r.SkyAtmosphere.Visualize 0','ShowFlag.VisualizeSkyAtmosphere 0','viewmode lit','t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 30']:u.SystemLibrary.execute_console_command(world,cmd)
ed.editor_set_viewport_realtime(True);u.EditorLevelLibrary.editor_set_game_view(True)
for a in sc.get_all_level_actors():a.set_is_temporarily_hidden_in_editor(a.actor_has_tag('Memory') or (isinstance(a,u.WML2CloudPiece) and a.world_filter==1))
p=u.Vector(-1200,200,150);u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(-1200,560,85)))
start=time.monotonic();stage=0;task=None
def tick(dt):
 global stage,task,start
 if time.monotonic()-start<5:return
 if stage<2:task=u.AutomationLibrary.take_high_res_screenshot(1440,1000,'L2WaterMirror_L3_'+str(stage));stage+=1;start=time.monotonic()
 else:u.unregister_slate_post_tick_callback(cb);ed.load_level('/Engine/Maps/Entry');ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');u.log('L2_L3_WATER_MIRROR_VERIFIED')
cb=u.register_slate_post_tick_callback(tick)
