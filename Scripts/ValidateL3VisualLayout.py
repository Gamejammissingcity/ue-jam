import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('RepairL3VisualLayout.py',('rounded','protected_state'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors={a.get_name():a for a in sc.get_all_level_actors()};warm=[fullsig(a) for a in actors.values()];before=json.loads((O/'protected-before.json').read_text());plan=json.loads((O/'layout-plan.json').read_text());allowed={x['object'] for x in plan};diff=[k for k,v in before.items() if k not in actors or not protected_state(fullsig(actors[k]),v,k in allowed)];assert not diff,diff
assert json.loads((O/'instance-counts-before.json').read_text())=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors.values() for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
texts=json.loads((O/'texts-before.json').read_text());assert all(str(actors[k].text_render.get_editor_property('text'))==v for k,v in texts.items())
for row in plan:
 a=actors[row['object']];assert all(abs(getattr(a.get_actor_location(),k)-row['position'][i])<.02 for i,k in enumerate(['x','y','z']));c=a.get_component_by_class(u.StaticMeshComponent)
 if c:assert c.is_visible()==row['visible']
for name in ['M8','Shortcut']:
 n=next(a for a in actors.values() if isinstance(a,u.WML3Point) and str(a.get_editor_property('id'))==name);w=next(a for a in actors.values() if a.get_actor_label()=='L3Art_'+name+'_Water');p=w.get_actor_location();np=n.get_actor_location();assert ((p.x-np.x)**2+(p.y-np.y)**2)**.5<145
hashes=json.loads((R/'SourceArt/L3/SoftLightingPilot/campaign-hashes.json').read_text());assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items() if '/L3/' not in p.replace('\\','/'))
(O/'validation.json').write_text(json.dumps(dict(original_actors_verified=len(before),visual_transforms_allowed=len(allowed),native_collision_interaction_preserved=True,original_texts_verified=len(texts),instances_unchanged=True,L1_L2_maps_unchanged=True,cloud_visual_centers_within_near_focus_radius=True),indent=2));u.log('VISUAL_LAYOUT_READBACK_OK')
