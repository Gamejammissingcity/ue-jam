"""Keep the final sample reviewable, without changing any campaign map."""
import unreal as u,json,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/WaterMirrorPrototype'
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
m=u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/M_C_StylizedOpaque');assert m
# These inherited physical controls do not affect an Unlit/Opaque shader.
for e in list(lib.get_material_expressions(m)):
 if isinstance(e,u.MaterialExpressionScalarParameter) and str(e.get_editor_property('parameter_name')) in ['Roughness','Opacity','NormalStrength']:lib.delete_material_expression(m,e)
lib.recompile_material(m);assert ae.save_loaded_asset(m)
assert ed.load_level('/Game/WaterMirrorTown/Levels/Tests/L3_WaterMirror_AB')
bylabel={a.get_actor_label():a for a in scene.get_all_level_actors()}
bylabel['Hero_0_Water'].static_mesh_component.set_material(0,m)
bylabel['Hero_Label_0'].text_render.set_text('C: STYLIZED')
assert ed.save_current_level()
before=json.loads((OUT/'campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items())
report=json.loads((OUT/'finalization.json').read_text())
report.update(preferred_candidate='C Stylized Opaque Unlit for current L3',physical_alternative='B Single Layer Water',campaign_level_preview=True,real_scene_problem='B reveals the submerged frame sill; temporary liner was tested but reduces the physical-transparency benefit.',state_presets=['/Game/Art/L3/WaterMirrorPrototype/Materials/MI_L3StylizedWater_'+n for n in ['Locked','Available','Using']],next_gate='Single-point runtime state binding and local activation/transfer effects, then packaged-level profiling before bulk replacement.',campaign_maps_unchanged=True)
(OUT/'finalization.json').write_text(json.dumps(report,indent=2))
u.log('WATER_MIRROR_FINAL_SAMPLE_REVIEWABLE')
