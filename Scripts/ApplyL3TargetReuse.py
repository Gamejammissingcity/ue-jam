import unreal as u,json,ast,re,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/TargetReuse';O.mkdir(parents=True,exist_ok=True);TAG='L3_TargetVisual'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(isinstance(a,u.WML3TargetVisual) for a in actors)
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
warmup=[fullsig(a) for a in actors];before={a.get_name():fullsig(a) for a in actors};instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeTargetReuse.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')};(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False));(O/'instance-counts-before.json').write_text(json.dumps(instances))
labels={a.get_actor_label():a for a in actors};templates={k:labels[v].static_mesh_component for k,v in dict(moon='L3ArchiveInterior_FinalWest_Emblem',water='L3ArchiveInterior_ArchiveReturn_Rune',post='L3ArchiveInterior_FinalWest_Pedestal',cap='L3ArchiveInterior_FinalWest_Cap').items()}
folder='/Game/Art/L3/TargetReuse';u.EditorAssetLibrary.make_directory(folder);mat=u.load_asset(folder+'/M_L3TargetFeedback')
if not mat:
 mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_L3TargetFeedback',folder,u.Material,u.MaterialFactoryNew());mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 color=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionVectorParameter,-400,0);color.set_editor_property('parameter_name','FeedbackColor');color.set_editor_property('default_value',u.LinearColor(.55,.16,.85,1))
 power=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionScalarParameter,-400,180);power.set_editor_property('parameter_name','FeedbackStrength');power.set_editor_property('default_value',4096)
 mul=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionMultiply,-150,0);u.MaterialEditingLibrary.connect_material_expressions(color,'',mul,'A');u.MaterialEditingLibrary.connect_material_expressions(power,'',mul,'B');u.MaterialEditingLibrary.connect_material_property(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR);u.MaterialEditingLibrary.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat)
made=[];hidden=[]
def fit(c,key,size,center,bottom,yaw=0):
 source=templates[key];m=source.static_mesh;c.set_static_mesh(m);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i in range(source.get_num_materials()):
  material=source.get_material(i);assert material and 'WorldGridMaterial' not in material.get_path_name();c.set_material(i,material)
 b=m.get_bounds();e=b.box_extent;s=u.Vector(size[0]/(e.x*2),size[1]/(e.y*2),size[2]/(e.z*2));rot=u.Rotator(yaw=yaw);origin=u.MathLibrary.transform_location(u.Transform(rotation=rot,scale=s),b.origin)
 c.set_relative_rotation(rot,False,False);c.set_relative_scale3d(s);c.set_relative_location(u.Vector(center[0]-origin.x,center[1]-origin.y,bottom+size[2]/2-origin.z),False,False)
 return m
for target in actors:
 if not isinstance(target,u.WML3Block) or not target.get_editor_property('target') or not target.get_component_by_class(u.StaticMeshComponent).is_visible():continue
 name=str(target.get_editor_property('id'));assert name in ['N1','N2','N3','StairA','StairB','AnchorA','AnchorB'];p=target.get_actor_location();w=target.get_editor_property('world_filter');ground=[]
 for floor in actors:
  if not isinstance(floor,u.WML3Block) or floor.get_editor_property('target') or floor.actor_has_tag('NoCollision') or floor.get_editor_property('world_filter') not in [-1,w]:continue
  o,e=floor.get_actor_bounds(False);top=o.z+e.z
  if floor.get_editor_property('stair_group') or floor.get_editor_property('timed'):continue
  if abs(p.x-o.x)<e.x and abs(p.y-o.y)<e.y and p.z-700<top<p.z-65:ground.append(top)
 bottom=max(ground) if ground else p.z-145;capbottom=-70;postheight=p.z+capbottom-bottom;assert postheight>0,(name,bottom)
 a=sc.spawn_actor_from_class(u.WML3TargetVisual,p);a.set_actor_label('L3TargetReuse_'+name);a.set_folder_path('L3/Art/TargetReuse');a.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if w==0 else 'Memory')];a.set_editor_property('target',target);a.set_actor_enable_collision(False)
 fit(a.get_editor_property('pedestal'),'post',(85,85,postheight),(0,0),bottom-p.z);fit(a.get_editor_property('cap'),'cap',(140,115,12),(0,0),capbottom)
 mesh=fit(a.get_editor_property('emblem'),'moon' if name.startswith('N') else 'water',(28,110,116),(0,0),-58,yaw=-90)
 slots=[i for i,s in enumerate(mesh.static_materials) if str(s.get_editor_property('imported_material_slot_name')) in ['Petal','Rune']];assert len(slots)==1,(name,[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.static_materials]);slot=slots[0];a.get_editor_property('emblem').set_material(slot,mat);a.set_editor_property('feedback_slot',slot)
 for old in [target]+[labels['L3Art_'+name+'_'+suffix] for suffix in ['Socket','RuneFin-100','RuneFin100','Crossbar']]:
  c=old.get_component_by_class(u.StaticMeshComponent);assert c.is_visible();c.set_visibility(False,False);c.set_cast_shadow(False);hidden.append(dict(object=old.get_name(),label=old.get_actor_label()))
 made.append(dict(object=a.get_name(),label=a.get_actor_label(),target=target.get_name(),id=name,mesh=mesh.get_path_name(),ground_z=bottom,floor_found=bool(ground),feedback_slot=slot))
assert len(made)==7 and len(hidden)==35
assert all(norm(fullsig(a))==norm(before[a.get_name()]) for a in actors)
assert instances=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'report.json').write_text(json.dumps(dict(original_actors=len(actors),new_actors=made,hidden=hidden,original_gameplay_collision_and_interactions_unchanged=True,protected_maps=protected,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('TARGET_REUSE_APPLY_OK')
