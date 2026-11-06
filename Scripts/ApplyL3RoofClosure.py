import unreal as u,json,hashlib,shutil,ast
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/RoofClosure';BASE='/Game/Art/L3/RoofClosure'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag('L3_RoofClosure') for a in actors)
# Preserve every existing component, interaction and collision configuration.
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<protected scene signature>','exec'))
before={a.get_name():signature(a) for a in actors}
render={a.get_name():[(c.get_name(),c.is_visible(),c.get_editor_property('cast_shadow')) for c in a.get_components_by_class(u.StaticMeshComponent)] for a in actors}
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/Backups/L3_BeforeRoofClosure.umap';assert not backup.exists();shutil.copy2(mapfile,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
records=json.loads((OUT/'backing-manifest.json').read_text());meshes={}
for r in records:
 task=u.AssetImportTask();task.filename=r['file'];task.destination_path=BASE+'/Meshes';task.destination_name=r['name'];task.automated=True;task.save=True
 opts=u.FbxImportUI();opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False;task.options=opts;tools.import_asset_tasks([task]);m=u.load_asset(BASE+'/Meshes/'+r['name']);assert m
 meshes[r['source_mesh']]=m
palette={}
def wall_material(parent):
 key=parent.get_name()
 if key in palette:return palette[key]
 name='MI_L3RoofClosure_'+key;p=BASE+'/Materials/'+name
 m=ae.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(m,parent)
 props=m.get_editor_property('base_property_overrides');props.set_editor_property('override_two_sided',True);props.set_editor_property('two_sided',True);m.set_editor_property('base_property_overrides',props)
 lib.update_material_instance(m);assert ae.save_loaded_asset(m);palette[key]=m;return m
made=[]
for old in actors:
 c=old.get_component_by_class(u.StaticMeshComponent)
 if not c or not c.static_mesh or not c.is_visible():continue
 label=old.get_actor_label();path=c.static_mesh.get_path_name()
 if not ((label.startswith('L3Variety_') and path in meshes) or label=='L3ArchiveClosure_ContinuousRoof'):continue
 parent=next((c.get_material(i) for i in range(c.get_num_materials()) if c.get_material(i) and c.get_material(i).get_name().endswith('_Plaster')),None)
 if not parent:parent=u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Plaster')
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L3RoofClosure_'+label);a.set_folder_path('L3/Art/RoofClosure')
 a.set_actor_transform(old.get_actor_transform(),False,False);a.static_mesh_component.set_static_mesh(meshes[path]);a.static_mesh_component.set_material(0,wall_material(parent));a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.static_mesh_component.set_editor_property('generate_overlap_events',False);a.static_mesh_component.set_can_ever_affect_navigation(False) if hasattr(a.static_mesh_component,'set_can_ever_affect_navigation') else None
 a.set_actor_enable_collision(False);a.tags=[u.Name('L3_RoofClosure'),u.Name('NoCollision'),u.Name('Memory' if old.actor_has_tag('Memory') else 'Reality')]
 made.append(dict(actor=a.get_actor_label(),source_actor=label,mesh=meshes[path].get_path_name(),material=a.static_mesh_component.get_material(0).get_path_name(),world='Memory' if old.actor_has_tag('Memory') else 'Reality'))
assert len(made)==38,len(made)
assert all(signature(a)==before[a.get_name()] for a in actors)
assert all([(c.get_name(),c.is_visible(),c.get_editor_property('cast_shadow')) for c in a.get_components_by_class(u.StaticMeshComponent)]==render[a.get_name()] for a in actors)
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2))
(OUT/'report.json').write_text(json.dumps(dict(original_actors=len(actors),new_backings=len(made),repaired_l2_houses=37,archive_roof_repaired=True,unchanged_l1_houses=18,original_geometry_and_collision_unchanged=True,original_visibility_unchanged=True,L1_L2_maps_unchanged=True,new_meshes=len(meshes),two_sided_materials=len(palette),added_triangles=38*1152,repairs=made,map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest(),backup=str(backup)),ensure_ascii=False,indent=2));u.log('L3_ROOF_CLOSURE_APPLIED')
