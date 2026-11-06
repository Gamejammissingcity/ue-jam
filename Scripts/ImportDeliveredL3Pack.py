import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';S=O/'Originals';base='/Game/Art/L3/DeliveredPack20261106';tools=u.AssetToolsHelpers.get_asset_tools();ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();u.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0');rows=[]
for key,file in [('Fountain','PENQUAN.fbx'),('Switch','SWITCH.fbx'),('Well','WELL.fbx'),('Stairs','楼梯.fbx')]:
 for combined in ([False,True] if key=='Switch' else [False]):
  dest=base+'/'+key+('/Combined' if combined else '/Parts');task=u.AssetImportTask();task.filename=str(S/file);task.destination_path=dest;task.destination_name='SM_Delivered'+key;task.automated=True;task.replace_existing=False;task.save=True;opt=u.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.import_materials=False;opt.import_textures=False;opt.static_mesh_import_data.combine_meshes=combined;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS;task.options=opt;tools.import_asset_tasks([task]);assert task.imported_object_paths,file
  for path in task.imported_object_paths:
   m=u.load_asset(path)
   if not isinstance(m,u.StaticMesh):continue
   b=m.get_bounds();rows.append(dict(kind=key,combined=combined,path=m.get_path_name(),origin=list(b.origin.to_tuple()),size=list((b.box_extent*2).to_tuple()),slots=[dict(name=str(s.get_editor_property('imported_material_slot_name')),material=m.get_material(i).get_path_name() if m.get_material(i) else None) for i,s in enumerate(m.static_materials)]))
textures={}
for key,file in [('Fountain','PENQUAN.png'),('SwitchBody','未命名.png'),('SwitchSigns','SIGN.png')]:
 task=u.AssetImportTask();task.filename=str(S/file);task.destination_path=base+'/Textures';task.destination_name='T_Delivered'+key;task.automated=True;task.replace_existing=False;task.save=True;tools.import_asset_tasks([task]);assert task.imported_object_paths;textures[key]=task.imported_object_paths[0]
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');scene=[]
for a in sc.get_all_level_actors():
 label=a.get_actor_label()
 if isinstance(a,u.WML3Point) or (isinstance(a,u.WML3Block) and (any(v in label for v in ['TerraceReturn','AlleyToRoof','RoofApproach','OldStreet_']) or label.startswith('Stair'))):
  p=a.get_actor_location();r=a.get_actor_rotation();o,e=a.get_actor_bounds(False);scene.append(dict(name=a.get_name(),label=label,type=a.get_class().get_name(),position=list(p.to_tuple()),rotation=[r.pitch,r.yaw,r.roll],bounds_center=list(o.to_tuple()),size=list((e*2).to_tuple()),id=str(a.get_editor_property('id')),tags=[str(t) for t in a.tags]))
(O/'import-report.json').write_text(json.dumps(dict(meshes=rows,textures=textures,candidates=scene,missing_source_textures=['Well_color.png','Image_0.png','Image_2.png']),ensure_ascii=False,indent=2),encoding='utf8');u.log('DELIVERED_L3_PACK_IMPORTED '+str(len(rows)))
