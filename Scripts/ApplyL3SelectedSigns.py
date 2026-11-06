"""A+D visual replacement for L3 signs. Original text, nodes and collision stay untouched."""
import unreal as u,json,ast,hashlib,shutil
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/SignpostApply';BASE='/Game/Art/L3/Signposts'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag('L3_SignpostArt') for a in actors),'Already applied'
bylabel={a.get_actor_label():a for a in actors};byname={a.get_name():a for a in actors}
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<protected scene signature>','exec'))
before={a.get_name():signature(a) for a in actors}
texts={a.get_name():str(a.text_render.get_editor_property('text')) for a in actors if isinstance(a,u.TextRenderActor)}
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/Backups/L3_BeforeSignpostApply.umap';assert not backup.exists();shutil.copy2(mapfile,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
meshes={}
for r in json.loads((OUT/'mesh-manifest.json').read_text()):
 t=u.AssetImportTask();t.filename=r['file'];t.destination_path=BASE+'/Meshes';t.destination_name=r['name'];t.automated=True;t.save=True
 opts=u.FbxImportUI();opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False;t.options=opts;tools.import_asset_tasks([t]);m=u.load_asset(BASE+'/Meshes/'+r['name']);assert m
 actual=m.get_bounds().box_extent*2;assert all(abs(x-y)<.01 for x,y in zip([actual.x,actual.y,actual.z],r['size_cm']))
 meshes[(r['type'],r['part'])]=m
def material(name,parent):
 m=tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());lib.set_material_instance_parent(m,u.load_asset(parent))
 props=m.get_editor_property('base_property_overrides');props.set_editor_property('override_two_sided',True);props.set_editor_property('two_sided',True);m.set_editor_property('base_property_overrides',props);lib.update_material_instance(m);assert ae.save_loaded_asset(m);return m
mats={'Board':material('MI_L3Sign_DarkWood','/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Wood'),'Post':material('MI_L3Sign_Timber','/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Wood_Light')}
retired={};made=[];records=[]
def hide(a):
 c=a.get_component_by_class(u.StaticMeshComponent);assert c
 retired[a.get_name()]=dict(label=a.get_actor_label(),visible=c.is_visible(),cast_shadow=c.get_editor_property('cast_shadow'))
 c.set_visibility(False,False);c.set_cast_shadow(False)
def add(key,part,type,center,size,world):
 m=meshes[(type,part)];b=m.get_bounds().box_extent*2
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*center));a.set_actor_label('L3Signs_'+key+'_'+part);a.set_folder_path('L3/Art/Signposts/'+type)
 c=a.static_mesh_component;c.set_static_mesh(m);c.set_material(0,mats[part]);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);a.set_actor_enable_collision(False)
 a.set_actor_scale3d(u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z));a.tags=[u.Name('L3_SignpostArt'),u.Name('NoCollision'),u.Name(world)]
 made.append(a);return a
boards=[a for a in actors if a.get_actor_label().startswith('L3Art_SignBoard_') and a.static_mesh_component.is_visible()]
assert len(boards)==47,len(boards)
for board in boards:
 suffix=board.get_actor_label()[len('L3Art_SignBoard_'):];text=byname[suffix];post=bylabel['L3Art_SignPost_'+suffix]
 content=str(text.text_render.get_editor_property('text'));type='A' if content in ['RouteIntel','WrongWay','TerraceGuide'] else 'D';world='Memory' if board.actor_has_tag('Memory') else 'Reality'
 o,e=board.get_actor_bounds(False);p,pe=post.get_actor_bounds(False);size=[e.x*2,8,e.z*2];center=[o.x,o.y,o.z]
 if type=='A':
  size[0]*=1.5;size[2]*=1.9;center[0]+=size[0]*.10
  for part in ['Post','Board','Arrow']:hide(bylabel['L3Art_'+content+'_'+part])
 newboard=add(suffix,'Board',type,center,size,world);newpost=add(suffix,'Post',type,[p.x,p.y,p.z],[max(16,pe.x*2),max(14,pe.y*2),pe.z*2],world)
 hide(board);hide(post)
 # Original text plane stays in front of the wooden front face.
 o2,e2=newboard.get_actor_bounds(False);assert o2.y-e2.y>text.get_actor_location().y
 records.append(dict(type=type,text_actor=text.get_name(),text=content,original_board=board.get_name(),original_post=post.get_name(),board=newboard.get_actor_label(),post=newpost.get_actor_label(),world=world,arrow_direction='+X' if type=='A' else None))
assert len(made)==94 and len(retired)==103,(len(made),len(retired))
assert all(signature(a)==before[a.get_name()] for a in actors),'Original gameplay/configuration changed'
assert all(str(byname[k].text_render.get_editor_property('text'))==v for k,v in texts.items())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2));(OUT/'original-texts.json').write_text(json.dumps(texts,ensure_ascii=False,indent=2))
(OUT/'report.json').write_text(json.dumps(dict(original_actors=len(actors),new_actors=len(made),A_signs=3,D_signs=44,retired_count=len(retired),retired=retired,signs=records,original_text_and_gameplay_unchanged=True,L1_L2_maps_unchanged=True,backup=str(backup),map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('L3_SIGNPOST_A_D_APPLY_OK')
