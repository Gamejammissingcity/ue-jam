"""Run in the full UE editor. Import isolated assets; never load or edit a level."""
import hashlib
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
SOURCE=ROOT/'SourceArt/L1/TGJ_L1_20261101/Supplement'
BASE='/Game/Art/L1/Supplement'
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
tools=unreal.AssetToolsHelpers.get_asset_tools()
lib=unreal.MaterialEditingLibrary
meshes_api=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assert meshes_api,'Run in the full UE editor, not the Python commandlet'
inspection=json.loads((SOURCE/'inspection.json').read_text(encoding='utf-8'))
manifest=json.loads((SOURCE/'manifest.json').read_text(encoding='utf-8'))
for item in manifest['files']:
    assert hashlib.sha256((SOURCE/item['path']).read_bytes()).hexdigest()==item['sha256'],item['path']
maps=[ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap',ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap']
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in maps}
# Resume only this script's dedicated import folders after checking their contents.
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
textures={};material_map={};bindings={}
for fbx in inspection['fbx']:
    for model in fbx['models']:
        for mat in model['materials']:
            name=mat['name'].split('\0')[0]
            refs=[t['files'][-1][0].replace('\\','/').split('/')[-1] for t in mat['textures'] if t['channel']=='DiffuseColor']
            assert len(set(refs))==1,(name,refs)
            if name in bindings:assert bindings[name]==refs[0],name
            bindings[name]=refs[0]

for info in inspection['textures']:
    filename=info['file'];name='T_L1Supp_'+Path(filename).stem.replace(' ','_')
    task=unreal.AssetImportTask();task.filename=str(SOURCE/'Original/colour'/filename);task.destination_path=BASE+'/Textures';task.destination_name=name;task.automated=True;task.save=True
    if not assets.does_asset_exist(BASE+'/Textures/'+name):tools.import_asset_tasks([task])
    tex=assets.load_asset(BASE+'/Textures/'+name);assert isinstance(tex,unreal.Texture2D)
    tex.set_editor_property('srgb',True);tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_DEFAULT);assert assets.save_loaded_asset(tex);textures[filename]=tex

master=assets.load_asset(BASE+'/Materials/M_L1Supp_BaseColor') if assets.does_asset_exist(BASE+'/Materials/M_L1Supp_BaseColor') else tools.create_asset('M_L1Supp_BaseColor',BASE+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(master)
sample=lib.create_material_expression(master,unreal.MaterialExpressionTextureSampleParameter2D);sample.set_editor_property('parameter_name','BaseColorTexture');sample.set_editor_property('texture',textures['w1.png']);sample.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
assert lib.connect_material_property(sample,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
for name,value,prop in [('Roughness',.8,unreal.MaterialProperty.MP_ROUGHNESS),('Metallic',0,unreal.MaterialProperty.MP_METALLIC)]:
    n=lib.create_material_expression(master,unreal.MaterialExpressionScalarParameter);n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);assert lib.connect_material_property(n,'',prop)
lib.recompile_material(master);assert assets.save_loaded_asset(master)
for key,filename in bindings.items():
    path=BASE+'/Materials/MI_L1Supp_'+key
    mi=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset('MI_L1Supp_'+key,BASE+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(mi,master)
    lib.update_material_instance(mi)
    lib.set_material_instance_texture_parameter_value(mi,'BaseColorTexture',textures[filename])
    assert lib.get_material_instance_texture_parameter_value(mi,'BaseColorTexture')==textures[filename],key
    assert assets.save_loaded_asset(mi);material_map[key]=mi

report=[]
for filename,subfolder,prefix in [('l1 addition.fbx','Addition','SM_L1Supp'),('longwood.fbx','Longwood','SM_L1Supp_Log')]:
    options=unreal.FbxImportUI();options.import_mesh=True;options.import_as_skeletal=False;options.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;options.automated_import_should_detect_type=False;options.import_materials=False;options.import_textures=False
    data=options.static_mesh_import_data;data.combine_meshes=False;data.auto_generate_collision=False;data.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task=unreal.AssetImportTask();task.filename=str(SOURCE/'Original'/filename);task.destination_path=BASE+'/Meshes/'+subfolder;task.destination_name=prefix;task.automated=True;task.save=True;task.options=options
    existing=assets.list_assets(BASE+'/Meshes/'+subfolder,recursive=True)
    assert all(Path(p.split('.')[0]).name.startswith(prefix) for p in existing),existing
    if not existing:tools.import_asset_tasks([task])
    paths=existing or list(task.imported_object_paths);assert paths,filename
    for path in paths:
        mesh=assets.load_asset(path);assert isinstance(mesh,unreal.StaticMesh),path
        slots=[]
        for i,slot in enumerate(mesh.static_materials):
            key=str(slot.get_editor_property('imported_material_slot_name'))
            if key not in material_map:key=str(slot.get_editor_property('material_slot_name'))
            assert key in material_map,(path,key)
            mesh.set_material(i,material_map[key]);slots.append(dict(slot=i,source_material=key,texture=bindings[key],instance=material_map[key].get_path_name()))
        assert assets.save_loaded_asset(mesh)
        b=mesh.get_bounds();v=meshes_api.get_number_verts(mesh,0);lods=meshes_api.get_lod_count(mesh);assert v>0 and lods>0
        size=[b.box_extent.x*2,b.box_extent.y*2,b.box_extent.z*2];assert min(size)>0 and max(size)<5000,(path,size)
        collision=meshes_api.get_simple_collision_count(mesh);assert collision==0,(path,collision)
        report.append(dict(source=filename,asset=path,vertices=v,lods=lods,size_cm=size,origin_cm=[b.origin.x,b.origin.y,b.origin.z],simple_collision_count=collision,materials=slots))
assert len(report)==14,len(report)
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==before[str(p)] for p in maps)
result=dict(destination=BASE,mesh_count=len(report),texture_count=len(textures),master_material_count=1,material_instance_count=len(material_map),combine_meshes=False,auto_generate_collision=False,maps_unchanged=True,source_hashes_verified=True,meshes=report,textures={k:v.get_path_name() for k,v in textures.items()},bindings=bindings,roughness=.8,metallic=0)
(SOURCE/'ue-import-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
unreal.log('L1_SUPPLEMENT_IMPORT_OK '+json.dumps(dict(meshes=len(report),textures=len(textures),materials=len(material_map),maps_unchanged=True)))
