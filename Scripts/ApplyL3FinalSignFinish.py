"""Replace all remaining L3 debug sign text with authored atlas faces; preserve gameplay."""
import unreal as u,json,ast,hashlib,shutil,re
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/FinalSignFinish';BASE='/Game/Art/L3/FinalSigns';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag('L3_FinalSignFace') for a in actors)
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};snap=instances_snapshot(actors);byname={a.get_name():a for a in actors};bylabel={a.get_actor_label():a for a in actors};mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeFinalSignFinish.umap';assert not backup.exists();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['Content/Art/L1','Content/Art/L2','Content/WaterMirrorTown/Levels'] for p in (R/folder).rglob('*') if p.is_file() and p!=mp}
assets=json.loads((O/'assets.json').read_text('utf8'));inventory=json.loads((O/'inventory-before.json').read_text('utf8'));textures={}
for row in assets['atlases']:
 t=u.AssetImportTask();t.filename=str(O/row['file']);t.destination_path=BASE+'/Textures';t.destination_name='T_SignAtlas_'+str(row['atlas']);t.automated=True;t.save=True;tools.import_asset_tasks([t]);tex=load(BASE+'/Textures/'+t.destination_name);tex.set_editor_property('srgb',True);tex.set_editor_property('address_x',u.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',u.TextureAddress.TA_CLAMP);assert ae.save_loaded_asset(tex);textures[row['atlas']]=tex
parent=ae.duplicate_asset('/Game/Art/L3/SignTextures20261106/M_SignPainted',BASE+'/M_SignAtlasPainted');assert parent
uv=lib.create_material_expression(parent,u.MaterialExpressionTextureCoordinate);row=lib.create_material_expression(parent,u.MaterialExpressionScalarParameter);row.set_editor_property('parameter_name','AtlasRow');row.set_editor_property('default_value',0)
crop=lib.create_material_expression(parent,u.MaterialExpressionCustom);crop.set_editor_property('code','return float2(UV.x*.99+.005, UV.y*.120+Row*.125+.0025);');crop.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT2);inputs=[]
for n in ['UV','Row']:
 ci=u.CustomInput();ci.set_editor_property('input_name',n);inputs.append(ci)
crop.set_editor_property('inputs',inputs);assert lib.connect_material_expressions(uv,'',crop,'UV');assert lib.connect_material_expressions(row,'',crop,'Row')
for e in lib.get_material_expressions(parent):
 if isinstance(e,u.MaterialExpressionTextureSampleParameter2D):assert lib.connect_material_expressions(crop,'',e,'UVs')
lib.recompile_material(parent);assert ae.save_loaded_asset(parent)
materials={}
for atlas in assets['atlases']:
 for i,label in enumerate(atlas['labels']):
  name='MI_'+re.sub('[^A-Za-z0-9]+','_',label).strip('_');m=tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());assert m;lib.set_material_instance_parent(m,parent);lib.set_material_instance_texture_parameter_value(m,'BaseTexture',textures[atlas['atlas']]);lib.set_material_instance_scalar_parameter_value(m,'AtlasRow',i);lib.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(.66,.64,.60,1));lib.update_material_instance(m);assert ae.save_loaded_asset(m);materials[label]=m
mesh=load('/Game/Art/L3/SignTextures20261106/SM_SignFace');made=[]
for row in inventory['texts']:
 a=byname[row['name']];board=bylabel['L3Signs_'+a.get_name()+'_Board'];p,e=board.get_actor_bounds(False);value=assets['mapping'][row['text']];width=min(e.x*1.90,e.z*1.84*4);height=width/4;cx=p.x
 if row['text'] in ['RouteIntel','WrongWay','TerraceGuide']:width=min(e.x*1.35,e.z*1.65*4);height=width/4;cx-=e.x*.18
 face=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(cx,p.y-e.y-.8,p.z));face.set_actor_label('L3FinalSign_'+a.get_actor_label());face.set_folder_path('L3/Art/FinalSigns');face.tags=[u.Name('L3_FinalSignFace'),u.Name('NoCollision')]+[t for t in a.tags if str(t) in ['Memory','Reality']];face.set_actor_enable_collision(False);c=face.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,materials[value]);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);c.set_cast_shadow(False);face.set_actor_scale3d(u.Vector(width/100,1,height/100));a.text_render.set_visibility(False,False)
 made.append(dict(original_text=a.get_name(),internal_name=row['text'],display=value,board=board.get_name(),face=face.get_name(),label=face.get_actor_label(),position=xyz(face.get_actor_location()),size_cm=[width,height],material=materials[value].get_path_name()))
assert len(made)==47
for a in actors:assert fullsig(a)==before[a.get_name()],a.get_actor_label()
assert instances_snapshot(actors)==snap
visible_texts=[];bad=[]
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.TextRenderComponent):
  if c.is_visible() and str(c.get_editor_property('text')).strip():visible_texts.append(a.get_actor_label())
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.is_visible() or not c.static_mesh:continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m or any(k in m.get_path_name() for k in ['WorldGridMaterial','DefaultMaterial','DefaultSurfaceMaterial']):bad.append(a.get_actor_label())
assert not visible_texts,visible_texts;assert not bad,bad;assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');(O/'instance-layout-before.json').write_text(json.dumps(snap,indent=2),encoding='utf8');(O/'report.json').write_text(json.dumps(dict(signs=made,replaced_count=47,atlas_count=5,visible_debug_text_count=0,visible_placeholder_material_count=0,original_actor_count=len(actors),final_actor_count=len(sc.get_all_level_actors()),original_geometry_collision_interactions_unchanged=True,instance_layout_unchanged=True,L1_L2_unchanged=True),ensure_ascii=False,indent=2),encoding='utf8');u.log('L3_FINAL_SIGN_APPLY_OK')
