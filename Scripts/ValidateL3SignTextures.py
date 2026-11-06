import unreal as u,json,ast,re
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SignTextures20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
actors=list(sc.get_all_level_actors());names={a.get_name():a for a in actors};before=json.loads((O/'protected-before.json').read_text('utf8'));report=json.loads((O/'report.json').read_text('utf8'))
for name,old in before.items():
 a=names[name];fullsig(a);now=fullsig(a);assert canonical(json.loads(norm(now)))==canonical(json.loads(norm(old))),name
for row in report['replaced_signs']:
 text=names[row['original_text']];face=names[row['face']];c=face.static_mesh_component
 assert str(text.text_render.get_editor_property('text'))==row['text'] and not text.text_render.is_visible()
 assert c.is_visible() and not face.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 assert c.get_material(0).get_path_name()==row['material']
 mat=c.get_material(0);tex=u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mat,'BaseTexture');assert tex.get_path_name()==row['texture']
 board=names[row['board']];p,e=board.get_actor_bounds(False);f=face.get_actor_location();assert abs(f.y-(p.y-e.y-.8))<.01
assert sum(a.actor_has_tag('L3_SignTexture') for a in actors)==13
(O/'validation.json').write_text(json.dumps(dict(passed=True,sign_count=13,original_actors_verified=len(before),original_text_content_retained=True,no_collision=True,saved_texture_bindings_verified=True),indent=2));u.log('L3_SIGN_TEXTURE_READBACK_OK')
