"""Finalize sample presets and screenshots, without touching campaign actors."""
import unreal as u,time,json,hashlib,traceback
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype';BASE='/Game/Art/L3/WaterMirrorPrototype'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/Tests/L3_WaterMirror_AB')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
stats={}
for key,name in [('Flat','M_Baseline_Flat'),('A','M_A_Surface'),('B','M_B_SingleLayerWater')]:
 m=u.load_asset(BASE+'/Materials/'+name);assert m
 st=lib.get_statistics(m)
 stats[key]={p:st.get_editor_property(p) for p in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers','num_vertex_texture_samples','num_pixel_texture_samples']}
 if key=='B':assert sum(isinstance(e,u.MaterialExpressionSingleLayerWaterMaterialOutput) for e in lib.get_material_expressions(m))==1
(OUT/'material-statistics.json').write_text(json.dumps(stats,indent=2))
parent=u.load_asset(BASE+'/Materials/M_B_SingleLayerWater')
presets=[]
for i,(name,tint,normal,roughness,edge,opacity) in enumerate([('Locked',(.025,.04,.05),.08,.4,.025,.38),('Available',(.018,.16,.20),.22,.2,.45,.12),('Using',(.02,.22,.30),.35,.16,1.5,.10)]):
 assetname='MI_WaterMirror_'+name;p=BASE+'/Materials/'+assetname
 m=ae.load_asset(p) if ae.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset(assetname,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(m,parent)
 for k,v in [('NormalStrength',normal),('Roughness',roughness),('EdgeIntensity',edge),('Opacity',opacity)]:lib.set_material_instance_scalar_parameter_value(m,k,v)
 lib.set_material_instance_vector_parameter_value(m,'SurfaceTint',u.LinearColor(*tint,1));lib.update_material_instance(m);assert ae.save_loaded_asset(m)
 bylabel['Hero_'+str(i)+'_Water'].static_mesh_component.set_material(0,m)
 bylabel['Hero_Label_'+str(i)].text_render.set_text(name.upper())
 presets.append(m.get_path_name())
for a in actors:
 if a.get_actor_label().startswith('Bench_'):a.set_is_temporarily_hidden_in_editor(True)
ed.editor_set_viewport_realtime(True);ed.editor_set_game_view(True)
for cmd in ['t.IdleWhenNotForeground 0','Slate.bAllowThrottling 0','t.MaxFPS 120']:u.SystemLibrary.execute_console_command(world,cmd)
def camera(p,t):
 p=u.Vector(*p);u.EditorLevelLibrary.set_level_viewport_camera_info(p,u.MathLibrary.find_look_at_rotation(p,u.Vector(*t)))
views=[('05_state_presets',(0,-1200,500),(0,-650,0)),('06_available_detail',(0,-900,180),(0,-650,0))]
state=dict(index=0,at=time.monotonic(),capture=False);camera(views[0][1],views[0][2])
def tick(dt):
 try:
  ed.editor_invalidate_viewports();elapsed=time.monotonic()-state['at']
  if not state['capture'] and elapsed>15:
   u.AutomationLibrary.take_high_res_screenshot(1440,900,str(OUT/(views[state['index']][0]+'.png')))
   state.update(capture=True,at=time.monotonic())
  elif state['capture'] and elapsed>3:
   state['index']+=1
   if state['index']==len(views):
    before=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
    (OUT/'finalization.json').write_text(json.dumps(dict(preferred_candidate='B Single Layer Water (visual preference; not proven faster)',state_presets=presets,runtime_state_binding=False,transfer_particles=False,campaign_maps_unchanged=True,next_gate='Match L3 exposure and reflections in a level-specific sample before bulk replacement.'),indent=2))
    u.unregister_slate_post_tick_callback(handle);u.log('WATER_MIRROR_SAMPLE_FINALIZED');u.SystemLibrary.quit_editor()
   else:camera(views[state['index']][1],views[state['index']][2]);state.update(at=time.monotonic(),capture=False)
 except Exception:
  (OUT/'finalization-error.txt').write_text(traceback.format_exc());u.unregister_slate_post_tick_callback(handle);u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
