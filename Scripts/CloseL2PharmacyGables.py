import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/PharmacyDetail';ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
verts=[];faces=[];poly=[(-785,854),(785,854),(785,934),(0,1378),(-785,934)]
for yc in [-1070,1070]:
 start=len(verts)
 for y in [yc-25,yc+25]:
  verts.extend((x,y,z) for x,z in poly)
 # Opposite cap faces and closed perimeter. No backface-only facade.
 for i in range(1,4):faces.extend([(start+1,start+i+2,start+i+1),(start+6,start+i+6,start+i+7)])
 for i in range(5):
  j=(i+1)%5;faces.extend([(start+i+1,start+j+1,start+j+6),(start+i+1,start+j+6,start+i+6)])
p=out/'SM_PharmacyGableCaps_Closed.obj';p.write_text('\n'.join(['o SM_PharmacyGableCaps']+['v %.5f %.5f %.5f'%v for v in verts]+['vt %.5f %.5f'%(v[0]/200,v[2]/200) for v in verts]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces]))
t=u.AssetImportTask();t.filename=str(p);t.destination_path='/Game/Art/L2/Detail/Meshes';t.destination_name='SM_PharmacyGableCaps';t.automated=True;t.save=True;t.replace_existing=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;t.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);assert t.imported_object_paths
mesh=u.load_asset('/Game/Art/L2/Detail/Meshes/SM_PharmacyGableCaps');mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);ae.save_loaded_asset(mesh,only_if_is_dirty=False)
g=u.load_asset('/Game/Art/L2/Detail/PCG_L2_GableClosures')
for n in g.nodes:
 st=n.get_settings()
 if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
 selector=st.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'));changed=False
 for e in entries:
  desc=e.get_editor_property('descriptor')
  if desc.get_editor_property('static_mesh')!=mesh:continue
  b=desc.get_editor_property('body_instance');b.set_editor_property('collision_enabled',u.CollisionEnabled.QUERY_AND_PHYSICS);b.set_editor_property('collision_profile_name',u.Name('BlockAll'));desc.set_editor_property('body_instance',b);e.set_editor_property('descriptor',desc);changed=True
 if changed:selector.set_editor_property('mesh_entries',entries)
ae.save_loaded_asset(g,only_if_is_dirty=False)
for a in sub.get_all_level_actors():
 if a.actor_has_tag('L2PCGGableClosures'):
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   if c.static_mesh==mesh:c.set_collision_profile_name('BlockAll');c.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
# Persist all instancing flags needed by the new graph's material interfaces.
materials=set()
for a in sub.get_all_level_actors():
 if not a.actor_has_tag('L2PCGPharmacyEnvelope'):continue
 for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   while isinstance(m,u.MaterialInstance):m=m.get_editor_property('parent')
   if m and m.get_path_name().startswith('/Game/Art/L2/'):materials.add(m)
for m in materials:
 u.MaterialEditingLibrary.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);ae.save_loaded_asset(m,only_if_is_dirty=False)
assert ls.save_current_level();u.log('L2_PHARMACY_GABLE_CLOSED materials='+str(len(materials)))
