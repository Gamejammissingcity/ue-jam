import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();src=Path('C:/Users/tiany/Downloads/L2L3/L2L3');dest='/Game/Art/L2/UserPack';out=r/'SourceArt/L2/UserPack';out.mkdir(parents=True,exist_ok=True)
for p in src.iterdir():shutil.copy2(p,out/p.name)
at=u.AssetToolsHelpers.get_asset_tools();report=[]
for f,name in [('WELL.fbx','Well'),('SWITCH.fbx','Switch'),('楼梯.fbx','Stairs')]:
 t=u.AssetImportTask();t.filename=str(src/f);t.destination_path=dest+'/'+name;t.automated=True;t.save=True;t.replace_existing=True;o=u.FbxImportUI();o.import_mesh=True;o.import_materials=True;o.import_textures=True;o.import_as_skeletal=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=False;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;at.import_asset_tasks([t])
 for path in t.imported_object_paths:
  m=u.load_asset(path)
  if isinstance(m,u.StaticMesh):
   b=m.get_bounds();report.append(dict(group=name,path=path,origin=list(b.origin.to_tuple()),extent=list(b.box_extent.to_tuple()),slots=[str(s.material_slot_name) for s in m.static_materials]))
(out/'import.json').write_text(json.dumps(report,indent=2));u.log('USERPACK_IMPORT_OK')
