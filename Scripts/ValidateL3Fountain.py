import unreal as u,json,math
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainApply'

# Production parent explicitly supports instancing for cooked builds.
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
parent_path='/Game/Art/L3/Fountain/Materials/M_L3ImpactRipple'
parent=ae.load_asset(parent_path) if ae.does_asset_exist(parent_path) else tools.duplicate_asset('M_L3ImpactRipple','/Game/Art/L3/Fountain/Materials',u.load_asset('/Game/Art/L3/FountainPrototype/Materials/M_ImpactRipple'))
parent.set_editor_property('used_with_instanced_static_meshes',True);lib.recompile_material(parent);assert ae.save_loaded_asset(parent)
for i in range(3):
 m=u.load_asset('/Game/Art/L3/Fountain/Materials/MI_L3FountainRipple'+str(i));lib.set_material_instance_parent(m,parent);lib.update_material_instance(m);assert ae.save_loaded_asset(m)

ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)

# Actor labels are not unique in this map; compare persistent object names instead.
import shutil
baseline_file=ROOT/'Content/__CodexAudit/FountainBefore/L3_MemoryMaze.umap'
baseline_file.parent.mkdir(parents=True,exist_ok=True)
shutil.copy2(ROOT/'Saved/Backups/L3_BeforeFountainEffects.umap',baseline_file)
def snap(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();c=a.get_component_by_class(u.StaticMeshComponent)
 return dict(label=a.get_actor_label(),transform=[p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z],actor_collision=a.get_actor_enable_collision(),tags=[str(t) for t in a.tags],mesh=c.static_mesh.get_path_name() if c and c.static_mesh else None,component_collision=str(c.get_collision_enabled()) if c else None,materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())] if c else [],visible=c.is_visible() if c else None)
assert ed.load_level('/Game/__CodexAudit/FountainBefore/L3_MemoryMaze')
baseline={a.get_name():snap(a) for a in sc.get_all_level_actors()}
assert len(baseline)==3705
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
current={a.get_name():snap(a) for a in sc.get_all_level_actors()}
assert len(current)==len(baseline)+2
for name,old in baseline.items():
 now=current[name];label=old['label']
 assert all(abs(x-y)<1e-4 for x,y in zip(now['transform'],old['transform'])),label
 for field in ['actor_collision','tags','mesh','component_collision']:assert now[field]==old[field],(label,field)
 if label!='FountainWater':assert now['materials']==old['materials'],label
 if label!='FountainBasin':assert now['visible']==old['visible'],label
(OUT/'all-original-actors-readback.json').write_text(json.dumps(dict(verified_actor_count=len(baseline),unique_actor_object_names=True,duplicate_labels_supported=True,added_actors=[n for n in current if n not in baseline],allowed_render_changes=['FountainWater material','FountainBasin mesh visibility']),indent=2))

actors=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in actors}
before=json.loads((OUT/'before.json').read_text())
assert len(actors)==3707
for label,old in before.items():
 a=by[label];p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();current=[p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z]
 assert all(abs(x-y)<1e-4 for x,y in zip(current,old['transform'])),label
 assert a.get_actor_enable_collision()==old['actor_collision'],label
 assert [str(t) for t in a.tags]==old['tags'],label
 c=a.get_component_by_class(u.StaticMeshComponent)
 if c:
  assert str(c.get_collision_enabled())==old['component_collision'],label
  assert (c.static_mesh.get_path_name() if c.static_mesh else None)==old['mesh'],label
  if label!='FountainWater':assert [c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]==old['materials'],label
assert not by['FountainBasin'].get_component_by_class(u.StaticMeshComponent).is_visible()
water=by['FountainWater'];assert str(water.get_editor_property('requires_flag'))=='L3_M5Active'
assert water.get_component_by_class(u.StaticMeshComponent).get_material(0).get_path_name().startswith('/Game/Art/L3/Fountain/')
fx=by['L3Art_Fountain_WaterEffects'];cs=fx.get_components_by_class(u.StaticMeshComponent);assert len(cs)==12
assert all(c.static_mesh and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and not c.get_editor_property('cast_shadow') for c in cs)
rings=fx.get_components_by_class(u.InstancedStaticMeshComponent);assert len(rings)==6 and sum(c.get_instance_count() for c in rings)==48
registry=u.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True);missing=[]
for asset in registry.get_assets_by_path('/Game/Art/L3/Fountain',recursive=True):
 for dep in registry.get_dependencies(asset.package_name,options):
  p=str(dep)
  if p.startswith('/Game/') and not registry.get_assets_by_package_name(dep):missing.append(p)
assert not missing,missing
(OUT/'readback.json').write_text(json.dumps(dict(original_actors_verified=len(baseline),actor_count=len(actors),original_transforms_and_collision_preserved=True,all_materials_preserved_except_fountain_water=True,basin_render_only_hidden=True,effect_components=len(cs),ripple_instances=48,missing_dependencies=missing,mechanism_requires_flag_preserved=True),indent=2))
baseline_file.unlink(missing_ok=True)
u.log('L3_FOUNTAIN_READBACK_OK')
