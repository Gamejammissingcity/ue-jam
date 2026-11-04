import unreal
registry=unreal.AssetRegistryHelpers.get_asset_registry();registry.search_all_assets(True)
packages={str(a.package_name) for a in registry.get_assets_by_path('/Game',recursive=True)}
options=unreal.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
missing=[]
for package in sorted(p for p in packages if p.startswith('/Game/WaterMirrorTown/')):
 for dependency in registry.get_dependencies(package,options) or []:
  path=str(dependency)
  if path.startswith('/Game/') and path not in packages:missing.append((package,path))
assert not missing,missing
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
def native_type(name):return type(unreal.get_default_object(unreal.load_class(None,'/Script/WaterMirrorTown.'+name)))
mazes=[a for a in actors if isinstance(a,native_type('WML3MazeDirector'))]
quests=[a for a in actors if isinstance(a,native_type('WMDirector'))]
assert len(mazes)==1 and len(quests)==1
assert quests[0].get_editor_property('chapter')==3
for method in ('is_exit_ready','is_mirror_available','toggle_stair','refresh','start_fountain','get_fountain_progress','can_enter_exit'):assert callable(getattr(mazes[0],method,None)),method
for method in ('can_complete_level','try_complete_level','save_game','continue_game'):assert callable(getattr(quests[0],method,None)),method
art=[a for a in actors if 'L3_SetDress' in [str(t) for t in a.tags]]
assert len(art)==1069,len(art)
assert all(a.static_mesh_component.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for a in art)
blocks={str(a.get_editor_property('id')):a for a in actors if isinstance(a,native_type('WML3Block'))}
for key in ('FountainWater','BrokenArch','ClosedMarket'):assert key in blocks,key
assert str(blocks['FountainWater'].get_editor_property('requires_flag'))=='L3_M5Active'
assert all(blocks[key].get_editor_property('world_filter')==0 for key in ('BrokenArch','ClosedMarket'))
points={str(a.get_editor_property('id')):a for a in actors if isinstance(a,native_type('WML3Point'))}
assert points['R5Exit'].get_editor_property('world_filter')==0
assert points['R5Exit'].get_editor_property('kind')==unreal.WMKind.EXIT
unreal.log('L3_FOUNTAIN_BLOCKERS_EXIT_ASSET_AUDIT_OK')
node_ids=[str(a.get_editor_property('id')) for a in actors if isinstance(a,native_type('WML3Point')) and a.get_editor_property('kind')!=unreal.WMKind.CHECKPOINT]
assert len(node_ids)==len(set(node_ids)),node_ids
for bp_path in ('/Game/WaterMirrorTown/Core/BP_WaterMirror','/Game/WaterMirrorTown/Core/BP_Checkpoint','/Game/WaterMirrorTown/Core/BP_Evidence'):
 bp=unreal.load_asset(bp_path);assert bp,bp_path
 unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.log('L3_ART_PRESERVED actors='+str(len(art))+' points='+str(len(node_ids)))
unreal.log('L3_PUBLIC_INTERFACE_ASSET_AUDIT_OK')
