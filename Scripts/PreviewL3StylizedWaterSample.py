"""Read-only campaign-level visual preview; save only new material instances."""
import unreal as u,time,json,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype';BASE='/Game/Art/L3/WaterMirrorPrototype'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
protected=json.loads((OUT/'campaign-hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
water=[bylabel['L3Art_ArchiveReturn_Water'],bylabel['L3Art_M9_Water']]
originals=[a.static_mesh_component.get_material(0) for a in water]
parent=u.load_asset(BASE+'/Materials/M_C_StylizedOpaque');assert parent
presets={}
for name,edge,tint,normal,rough,opacity in [('Locked',.025,(.025,.04,.05),.08,.4,.38),('Available',.45,(.018,.16,.20),.22,.20,.12),('Using',1.5,(.02,.22,.30),.35,.16,.10)]:
 asset='MI_L3StylizedWater_'+name;p=BASE+'/Materials/'+asset
 m=ae.load_asset(p) if ae.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset(asset,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(m,parent)
 for k,v in [('EdgeIntensity',edge),('NormalStrength',normal),('Roughness',rough),('Opacity',opacity)]:lib.set_material_instance_scalar_parameter_value(m,k,v)
 lib.set_material_instance_vector_parameter_value(m,'SurfaceTint',u.LinearColor(*tint,1));lib.set_material_instance_scalar_parameter_value(m,'ExposureScale',4096);lib.set_material_instance_scalar_parameter_value(m,'RippleContrast',.04 if name=='Locked' else .22 if name=='Available' else .35);lib.update_material_instance(m);assert ae.save_loaded_asset(m);presets[name]=m
for a in actors:
 tags={str(t) for t in a.tags};wrong='Reality' in tags
 try:wrong=wrong or a.get_editor_property('world_filter')==0
 except Exception:pass
 a.set_is_temporarily_hidden_in_editor(wrong)
ed.editor_set_viewport_realtime(True);ed.editor_set_game_view(True)
p=u.Vector(23400,3800,2540);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(23200,4200,2290)))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for cmd in ['t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 120']:u.SystemLibrary.execute_console_command(world,cmd)
views=[('12_L3_style_original',None),('13_L3_style_available','Available'),('14_L3_style_locked','Locked'),('15_L3_style_using','Using')]
state=dict(index=0,at=time.monotonic(),capture=False)
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['capture'] and elapsed>(18 if state['index']==0 else 8):
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['index']][0]+'.png')))
   state.update(capture=True,at=time.monotonic())
  elif state['capture'] and elapsed>3:
   state['index']+=1
   if state['index']==len(views):
    for a,m in zip(water,originals):a.static_mesh_component.set_material(0,m)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
    (OUT/'L3-style-preview-audit.json').write_text(json.dumps(dict(campaign_maps_unchanged=True,preview_only=True,water_actors=[a.get_actor_label() for a in water],state_materials={k:v.get_path_name() for k,v in presets.items()},level_exposure_note='L3 uses -14 exposure bias; edge intensity is tuned to this existing lighting. Original map materials restored before quitting; no map save.',runtime_binding=False),indent=2))
    u.unregister_slate_post_tick_callback(handle);u.log('L3_WATER_PREVIEW_OK');u.SystemLibrary.quit_editor()
   else:
    _,preset=views[state['index']]
    for a in water:a.static_mesh_component.set_material(0,presets[preset])
    state.update(at=time.monotonic(),capture=False)
 except Exception:
  (OUT/'L3-style-preview-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
