import unreal,json
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();src=r/'SourceArt/Quaternius/StylizedNatureMegaKit';manifest=json.loads((src/'import-manifest.json').read_text());base='/Game/Art/Quaternius/Nature';ae=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);at=unreal.AssetToolsHelpers.get_asset_tools();unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
textures={};materials={};report=[]
for texname in sorted({v['texture'] for v in manifest['materials'].values()}):
 path=base+'/Textures/T_'+Path(texname).stem
 if not ae.does_asset_exist(path):
  t=unreal.AssetImportTask();t.filename=str(src/'Standard/Textures'/texname);t.destination_path=base+'/Textures';t.destination_name='T_'+Path(texname).stem;t.automated=True;t.save=True;at.import_asset_tasks([t])
 textures[texname]=ae.load_asset(path);assert textures[texname]
for name,d in manifest['materials'].items():
 path=base+'/Materials/M_'+name
 if ae.does_asset_exist(path):materials[name]=ae.load_asset(path);continue
 m=at.create_asset('M_'+name,base+'/Materials',unreal.Material,unreal.MaterialFactoryNew());m.set_editor_property('two_sided',True)
 if d['masked']:m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED);m.set_editor_property('opacity_mask_clip_value',.2)
 leafy=name.startswith('Leaves') or name in ['Grass','Flowers']
 if leafy:m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
 n=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionTextureSample);n.set_editor_property('texture',textures[d['texture']]);assert unreal.MaterialEditingLibrary.connect_material_property(n,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
 if d['masked']:assert unreal.MaterialEditingLibrary.connect_material_property(n,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
 if leafy:unreal.MaterialEditingLibrary.connect_material_property(n,'RGB',unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
 rough=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant);rough.set_editor_property('r',.85);unreal.MaterialEditingLibrary.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS);unreal.MaterialEditingLibrary.recompile_material(m);ae.save_loaded_asset(m);materials[name]=m
for name in manifest['models']:
 path=base+'/Meshes/SM_'+name
 if not ae.does_asset_exist(path):
  opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;opt.automated_import_should_detect_type=False;opt.import_materials=False;opt.import_textures=False;data=opt.static_mesh_import_data;data.combine_meshes=True;data.auto_generate_collision=False
  t=unreal.AssetImportTask();t.filename=str(src/'Standard/FBX'/(name+'.fbx'));t.destination_path=base+'/Meshes';t.destination_name='SM_'+name;t.automated=True;t.save=True;t.options=opt;at.import_asset_tasks([t])
 m=ae.load_asset(path);assert isinstance(m,unreal.StaticMesh),path
 slots=[]
 for i,slot in enumerate(m.get_editor_property('static_materials')):
  key=str(slot.get_editor_property('imported_material_slot_name'))
  if key not in materials:key=str(slot.get_editor_property('material_slot_name'))
  assert key in materials,(name,key)
  m.set_material(i,materials[key]);slots.append(key)
 ae.save_loaded_asset(m);b=m.get_bounds();report.append(dict(name=name,asset=path,materials=slots,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z]))
(src/'ue-import-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('NATURE_IMPORT_OK '+str(len(report)))
