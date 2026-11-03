import unreal as u,json
from pathlib import Path
root=Path(u.Paths.project_dir()); src=root/'SourceArt/Quaternius/L2MegaKits'
props=src/'fantasy-props-megakit/Exports'
village=src/'medieval-village-megakit/Medieval Village MegaKit[Standard]'
dest='/Game/Art/L2/Quaternius'
tools=u.AssetToolsHelpers.get_asset_tools()
selections={
'Props':(props,['Crate_Wooden','Barrel','Bucket_Wooden_1','Rope_1','Rope_2','Cabinet','Shelf_Simple','Shelf_Small_Bottles','Bookcase_2','Table_Large','Chair_1','Bench','Stool','Potion_1','Potion_2','Potion_4','Bottle_1','SmallBottles_1','Book_5','Book_Stack_1','Scroll_1','Pot_1','Pot_1_Lid','Vase_2','CandleStick','Lantern_Wall','Stall_Empty','FarmCrate_Empty','Workbench_Drawers']),
'Village':(village,['Wall_Plaster_Straight','Wall_Plaster_Door_Flat','Wall_Plaster_Window_Wide_Flat','DoorFrame_Flat_WoodDark','Door_1_Flat','Floor_WoodDark','Floor_Brick','Roof_RoundTiles_6x8','Roof_Front_Brick6','Stair_Interior_Simple','Balcony_Simple_Straight','Balcony_Simple_Corner','Prop_Support','Prop_Vine1','Prop_Crate','Prop_Brick1','Prop_WoodenFence_Single'])
}
def imp(path,folder,name=None,fbx=False):
 target=folder+'/'+(name or path.stem)
 if u.EditorAssetLibrary.does_asset_exist(target):return u.load_asset(target)
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=folder;t.destination_name=name or path.stem;t.automated=True;t.save=True;t.replace_existing=False
 if fbx:
  o=u.FbxImportUI();o.import_mesh=True;o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.automated_import_should_detect_type=False
  o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o
 tools.import_asset_tasks([t])
 if not t.imported_object_paths:raise RuntimeError('Import failed '+str(path))
 return u.load_asset(t.imported_object_paths[0])
mats={}; meshes={}
for group,(base,names) in selections.items():
 for name in names:
  g=json.loads((base/'glTF'/(name+'.gltf')).read_text())
  for m in g.get('materials',[]):
   key=(group,m['name'])
   if key in mats:continue
   pbr=m.get('pbrMetallicRoughness',{}); matname='M_'+group+'_'+m['name']
   mat=tools.create_asset(matname,dest+'/Materials',u.Material,u.MaterialFactoryNew())
   if not mat:mat=u.load_asset(dest+'/Materials/'+matname)
   mat.set_editor_property('two_sided',True)
   if 'baseColorTexture' in pbr:
    img=g['images'][g['textures'][pbr['baseColorTexture']['index']]['source']]['uri']
    tex=imp(base/'glTF'/img,dest+'/Textures/'+group)
    e=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionTextureSample,0,0);e.texture=tex
    u.MaterialEditingLibrary.connect_material_property(e,'RGB',u.MaterialProperty.MP_BASE_COLOR)
   else:
    e=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant3Vector,0,0)
    c=pbr.get('baseColorFactor',[.55,.42,.25,1]);e.constant=u.LinearColor(*c[:3],1)
    u.MaterialEditingLibrary.connect_material_property(e,'',u.MaterialProperty.MP_BASE_COLOR)
   r=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant,0,200);r.r=.95
   u.MaterialEditingLibrary.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
   u.MaterialEditingLibrary.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat);mats[key]=mat
  mesh=imp(base/'FBX'/(name+'.fbx'),dest+'/Meshes/'+group,'SM_'+name,True)
  for i,slot in enumerate(mesh.static_materials):
   sn=str(slot.material_slot_name)
   candidate=next((mat for (grp,mn),mat in mats.items() if grp==group and (sn==mn or sn.replace('.','_')==mn.replace('.','_'))),None)
   if not candidate and len(g.get('materials',[]))==1:candidate=mats[(group,g['materials'][0]['name'])]
   if candidate:mesh.set_material(i,candidate)
  u.EditorAssetLibrary.save_loaded_asset(mesh)
  b=mesh.get_bounds()
  meshes[name]=dict(path=mesh.get_path_name(),origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z],slots=[str(x.material_slot_name) for x in mesh.static_materials])
(root/'Artifacts/L2-imported-assets.json').write_text(json.dumps(meshes,indent=2),encoding='utf8')
u.log('L2_QUATERNIUS_IMPORT_OK '+str(len(meshes)))
