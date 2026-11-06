import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();src=Path('C:/Users/tiany/Downloads/L2L3/L2L3');at=u.AssetToolsHelpers.get_asset_tools();t=u.AssetImportTask();t.filename=str(src/'PENQUAN.fbx');t.destination_path='/Game/Art/L2/UserPack/Fountain';t.automated=True;t.save=True;t.replace_existing=True;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=False;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;at.import_asset_tasks([t]);data=[]
for p in t.imported_object_paths:
 m=u.load_asset(p)
 if isinstance(m,u.StaticMesh):
  b=m.get_bounds();data.append(dict(path=p,origin=list(b.origin.to_tuple()),extent=list(b.box_extent.to_tuple()),slots=[str(s.material_slot_name) for s in m.static_materials]))
t=u.AssetImportTask();t.filename=str(src/'PENQUAN.png');t.destination_path='/Game/Art/L2/UserPack/Fountain';t.destination_name='T_Fountain';t.automated=True;t.save=True;t.replace_existing=True;at.import_asset_tasks([t]);tex=u.load_asset(t.imported_object_paths[0]);m=u.load_asset('/Game/Art/L2/UserPack/Fountain/M_Fountain') or at.create_asset('M_Fountain','/Game/Art/L2/UserPack/Fountain',u.Material,u.MaterialFactoryNew());lib=u.MaterialEditingLibrary;lib.delete_all_material_expressions(m);e=lib.create_material_expression(m,u.MaterialExpressionTextureSample);e.texture=tex;lib.connect_material_property(e,'RGB',u.MaterialProperty.MP_BASE_COLOR);v=lib.create_material_expression(m,u.MaterialExpressionConstant);v.r=.9;lib.connect_material_property(v,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m)
for d in data:
 mesh=u.load_asset(d['path'])
 for i in range(max(1,len(mesh.static_materials))):mesh.set_material(i,m)
 u.EditorAssetLibrary.save_loaded_asset(mesh)
(r/'SourceArt/L2/UserPack/fountain.json').write_text(json.dumps(data,indent=2));u.log('FOUNTAIN_IMPORTED_OK')
