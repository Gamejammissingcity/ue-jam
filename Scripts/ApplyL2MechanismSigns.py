import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();o=r/'SourceArt/L2/MechanismSigns';base='/Game/Art/L2/MechanismSigns';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);at=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sc.get_all_level_actors());rows=json.loads((o/'assets.json').read_text());byname={a.get_name():a for a in actors}
def sig(a):
 t=a.get_actor_transform();q=a.get_actor_rotation();v=dict(cls=a.get_class().get_path_name(),pose=[*t.translation.to_tuple(),q.pitch,q.yaw,q.roll,*t.scale3d.to_tuple()],tags=[str(x) for x in a.tags],collision=a.get_actor_enable_collision())
 if isinstance(a,u.StaticMeshActor):
  c=a.static_mesh_component;v.update(mesh=c.static_mesh.get_path_name() if c.static_mesh else None,materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],profile=str(c.get_collision_profile_name()))
 return v
before={a.get_name():sig(a) for a in actors};assert not any(a.actor_has_tag('L2MechanismSign') for a in actors)
if not (o/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',o/'before.umap')
parent=at.create_asset('M_L2PaintedSign',base,u.Material,u.MaterialFactoryNew());assert parent
parent.set_editor_property('two_sided',False);tex=lib.create_material_expression(parent,u.MaterialExpressionTextureSampleParameter2D);tex.set_editor_property('parameter_name','SignTexture');assert lib.connect_material_property(tex,'RGB',u.MaterialProperty.MP_BASE_COLOR)
rough=lib.create_material_expression(parent,u.MaterialExpressionConstant);rough.set_editor_property('r',.95);assert lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS);lib.recompile_material(parent)
t=u.AssetImportTask();t.filename=str(o/'L2PaintedSign.obj');t.destination_path=base;t.destination_name='SM_L2PaintedSign';t.automated=True;t.save=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;t.options=opt;at.import_asset_tasks([t]);mesh=u.load_asset(base+'/SM_L2PaintedSign');assert mesh
made=[]
for row in rows:
 a=byname[row['name']];assert isinstance(a,u.TextRenderActor) and str(a.text_render.get_editor_property('text'))==row['text']
 t=u.AssetImportTask();t.filename=str(o/row['file']);t.destination_path=base+'/Textures';t.destination_name='T_'+row['name'];t.automated=True;t.save=True;at.import_asset_tasks([t]);tx=u.load_asset(base+'/Textures/'+t.destination_name);assert tx;tx.set_editor_property('srgb',True);tx.set_editor_property('address_x',u.TextureAddress.TA_CLAMP);tx.set_editor_property('address_y',u.TextureAddress.TA_CLAMP);ae.save_loaded_asset(tx)
 mi=at.create_asset('MI_'+row['name'],base+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(mi,parent);lib.set_material_instance_texture_parameter_value(mi,'SignTexture',tx);lib.update_material_instance(mi);assert ae.save_loaded_asset(mi)
 p=a.get_actor_location();face=sc.spawn_actor_from_class(u.StaticMeshActor,p,a.get_actor_rotation());face.set_actor_label('L2SignTexture_'+a.get_actor_label());face.set_folder_path('L2/Art/MechanismSigns');face.tags=[u.Name('L2MechanismSign'),u.Name('NoCollision')]+list(a.tags);face.set_actor_enable_collision(False);c=face.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mi);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);c.set_cast_shadow(False);face.set_actor_scale3d(u.Vector(1,row['width_cm']/100,row['height_cm']/25));a.text_render.set_visibility(False,False)
 made.append(dict(text=row['text'],original=a.get_name(),face=face.get_name(),material=mi.get_path_name(),location=list(p.to_tuple()),width_cm=row['width_cm']))
# TextureSample parameter must have a valid default for clean shader compilation.
tex.set_editor_property('texture',tx);lib.recompile_material(parent);assert ae.save_loaded_asset(parent)
assert all(sig(a)==before[a.get_name()] for a in actors);assert ed.save_current_level();assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
now={a.get_name():a for a in sc.get_all_level_actors()}
for n,s in before.items():assert sig(now[n])==s,n
for row in made:
 assert not now[row['original']].text_render.is_visible();face=now[row['face']];assert face.static_mesh_component.get_material(0).get_path_name()==row['material'];assert not face.get_actor_enable_collision()
assert now['TextRenderActor_1'].text_render.is_visible()
(o/'report.json').write_text(json.dumps(dict(count=len(made),signs=made,reload_verified=True,original_actors_preserved=True,doctor_placeholder_annotation_preserved=True),ensure_ascii=False,indent=2),encoding='utf8');u.log('L2_MECHANISM_SIGNS_OK')
