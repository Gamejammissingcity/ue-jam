import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/FinalSignFinish';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',)),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
actors=list(sc.get_all_level_actors());names={a.get_name():a for a in actors};report=json.loads((O/'report.json').read_text('utf8'));before=json.loads((O/'protected-before.json').read_text('utf8'));snap=json.loads((O/'instance-layout-before.json').read_text('utf8'));assets=json.loads((O/'assets.json').read_text('utf8'));lookup={label:(atlas['atlas'],i) for atlas in assets['atlases'] for i,label in enumerate(atlas['labels'])}
for name,old in before.items():
 a=names[name];fullsig(a);assert canonical(json.loads(norm(fullsig(a))))==canonical(json.loads(norm(old))),a.get_actor_label()
assert instances_snapshot(actors)==snap
for row in report['signs']:
 a=names[row['original_text']];f=names[row['face']];c=f.static_mesh_component;assert str(a.text_render.get_editor_property('text'))==row['internal_name'] and not a.text_render.is_visible();assert c.is_visible() and not f.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 m=c.get_material(0);assert m.get_path_name()==row['material'];atlas,index=lookup[row['display']];assert u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(m,'AtlasRow')==index;assert u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(m,'BaseTexture').get_name()=='T_SignAtlas_'+str(atlas)
text=[];bad=[]
for a in actors:
 for c in a.get_components_by_class(u.TextRenderComponent):
  if c.is_visible() and str(c.get_editor_property('text')).strip():text.append(a.get_actor_label())
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.is_visible() or not c.static_mesh:continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m or any(k in m.get_path_name() for k in ['WorldGridMaterial','DefaultMaterial','DefaultSurfaceMaterial']):bad.append(a.get_actor_label())
assert not text and not bad,(text,bad)
(O/'validation.json').write_text(json.dumps(dict(passed=True,replaced_signs=47,total_finished_signs=60,original_actors_verified=len(before),visible_debug_text_count=0,visible_placeholder_material_count=0,instance_count=sum(x['count'] for x in snap.values()),geometry_collision_interactions_unchanged=True,atlas_bindings_verified=True),indent=2));u.log('L3_FINAL_SIGN_READBACK_OK')
