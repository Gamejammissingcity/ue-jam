import unreal as u,json
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/RoofClosure';BASE='/Game/Art/L3/RoofClosure'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
manifest=json.loads((OUT/'backing-manifest.json').read_text())
mtl=OUT/'MeshSources/RoofBacking.mtl';mtl.write_text('newmtl RoofSurface\nKd 0.3 0.3 0.3\nnewmtl WallSurface\nKd 0.7 0.7 0.6\n')
for r in manifest:
 path=Path(r['file']);lines=path.read_text().splitlines();base=[x for x in lines if not x.startswith(('f ','usemtl ','mtllib '))];faces=[x for x in lines if x.startswith('f ')]
 assert len(faces)==1152
 if not r.get('obj_y_reflected_for_unreal'):
  base=[('v %.6f %.6f %.6f'%(float(x.split()[1]),-float(x.split()[2]),float(x.split()[3]))) if x.startswith('v ') else x for x in base];r['obj_y_reflected_for_unreal']=True
 output=['mtllib RoofBacking.mtl']+base;previous=None
 for i,line in enumerate(faces):
  role='RoofSurface' if i<1024 and i%4<2 else 'WallSurface'
  if role!=previous:output.append('usemtl '+role);previous=role
  output.append(line)
 path.write_text('\n'.join(output))
 task=u.AssetImportTask();task.filename=str(path);task.destination_path=BASE+'/Meshes';task.destination_name=r['name'];task.automated=True;task.replace_existing=True;task.save=True
 opts=u.FbxImportUI();opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False;task.options=opts;tools.import_asset_tasks([task])
 m=u.load_asset(BASE+'/Meshes/'+r['name']);assert len(m.static_materials)==2,[str(x) for x in m.static_materials]
def material(parent):
 name='MI_L3RoofClosure_'+parent.get_name();p=BASE+'/Materials/'+name
 if ae.does_asset_exist(p):return ae.load_asset(p)
 m=tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(m,parent)
 props=m.get_editor_property('base_property_overrides');props.set_editor_property('override_two_sided',True);props.set_editor_property('two_sided',True);m.set_editor_property('base_property_overrides',props);lib.update_material_instance(m);ae.save_loaded_asset(m);return m
(OUT/'backing-manifest.json').write_text(json.dumps(manifest,indent=2))
report=json.loads((OUT/'report.json').read_text());by={a.get_actor_label():a for a in sc.get_all_level_actors()}
for r in report['repairs']:
 a=by[r['actor']];old=by[r['source_actor']];c=old.get_component_by_class(u.StaticMeshComponent)
 roof=next(c.get_material(i) for i in range(c.get_num_materials()) if c.get_material(i) and c.get_material(i).get_name().endswith('_RoofTiles_Red'))
 wall=next((c.get_material(i) for i in range(c.get_num_materials()) if c.get_material(i) and c.get_material(i).get_name().endswith('_Plaster')),u.load_asset('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Plaster'))
 mesh=a.static_mesh_component.static_mesh
 for i,slot in enumerate(mesh.static_materials):
  key=str(slot.get_editor_property('imported_material_slot_name'));assert key in ['RoofSurface','WallSurface'],key
  a.static_mesh_component.set_material(i,material(roof if key=='RoofSurface' else wall))
 r['materials']=[a.static_mesh_component.get_material(i).get_path_name() for i in range(2)]
assert ed.save_current_level()
import hashlib
report.update(roof_and_wall_materials_separated=True,map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest())
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));u.log('ROOF_CLOSURE_MATERIAL_REFINEMENT_OK')
