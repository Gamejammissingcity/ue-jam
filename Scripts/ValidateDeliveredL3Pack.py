import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());by={a.get_name():a for a in actors};before=json.loads((O/'protected-before.json').read_text('utf8'));report=json.loads((O/'apply-report.json').read_text('utf8'));allowed=set(report['allowed_cosmetic_changes'])
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',)),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for name,old in before.items():
 a=by[name];fullsig(a)
 if name not in allowed:assert canonical(json.loads(norm(fullsig(a))))==canonical(json.loads(norm(old))),name
 if 'sign_text' in old:assert str(a.text_render.get_editor_property('text'))==old['sign_text']
assert len(actors)==report['final_actor_count']==len(before)+18
new=[a for a in actors if a.actor_has_tag('L3_DeliveredPack')];assert len(new)==18;bad=[]
for a in new:
 assert not a.get_actor_enable_collision()
 for c in a.get_components_by_class(u.StaticMeshComponent):
  assert c.static_mesh and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events')
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m or any(n in m.get_path_name() for n in ['WorldGridMaterial','DefaultMaterial']):bad.append(a.get_name())
assert not bad
for row in report['well_replacements']:
 water=by[row['water_actor']];old=before[row['water_actor']];p=water.get_actor_location();assert abs(p.x-old['position'][0])<.001 and abs(p.y-old['position'][1])<.001
layout=json.loads((O/'instance-layout-before.json').read_text());now=instances_snapshot([a for a in actors if a.get_name() in before]);fx=next(a for a in actors if isinstance(a,u.WML3FountainVisual))
for key,r in layout.items():
 if key.startswith(fx.get_name()+':'):assert now[key]['count']==r['count']
 else:assert now[key]==r,key
assert len([a for a in actors if isinstance(a,u.WML3DeliveredSwitch)])==1
assert fx.get_editor_property('base_water_surface').static_mesh and not by[next(a.get_name() for a in actors if a.get_actor_label()=='FountainWater')].get_editor_property('mesh').is_visible()
(O/'validation.json').write_text(json.dumps(dict(original_actors=len(before),new_actors=18,well_models=16,clockwork_models=2,all_gameplay_sources_preserved=True,all_other_instance_transforms_preserved=True,original_text_contents_preserved=True,water_mirror_xy_preserved=True,visible_default_materials=bad,base_water_surface_bound=True,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('DELIVERED_PACK_READBACK_OK')
