"""Reuse the L2 painted sky/cloud material without changing L3 gameplay or lighting."""
import unreal as u,json,ast,re,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/L2SkyMigration';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
source='/Game/Art/L2/Sky/M_L2_CyanPaintedSky';material=u.load_asset(source);assert material
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True);deps=[str(x) for x in u.AssetRegistryHelpers.get_asset_registry().get_dependencies(source,options)]
for p in deps:
 if p.startswith('/Game/'):assert ae.does_asset_exist(p),p
expressions=lib.get_material_expressions(material);custom=[e.get_editor_property('code') for e in expressions if isinstance(e,u.MaterialExpressionCustom)];assert custom and any('cloud' in s for s in custom)
parentpath='/Game/Art/L3/Sky/MI_L3_L2PaintedSky';instance=u.load_asset(parentpath)
if not instance:instance=u.AssetToolsHelpers.get_asset_tools().create_asset('MI_L3_L2PaintedSky','/Game/Art/L3/Sky',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
lib.set_material_instance_parent(instance,material);lib.set_material_instance_scalar_parameter_value(instance,'SkyLuminance',10000);ae.save_loaded_asset(instance)
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')};baseline=R/'Content/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline.umap';protected[str(baseline)]=hashlib.sha256(baseline.read_bytes()).hexdigest();sourcefile=R/'Content/Art/L2/Sky/M_L2_CyanPaintedSky.uasset';sourcehash=hashlib.sha256(sourcefile.read_bytes()).hexdigest();records=[]
reportfile=O/'apply-report.json';assert not reportfile.exists(),'Already applied: inspect report rather than duplicating'
for path,pilot in [('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze',False),('/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation',True)]:
 assert ed.load_level(path);actors=list(sc.get_all_level_actors());warm=[fullsig(a) for a in actors];before={a.get_name():fullsig(a) for a in actors};instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)};key='pilot' if pilot else 'formal';(O/(key+'-before.json')).write_text(json.dumps(before,ensure_ascii=False));mp=R/'Content'/(path[6:]+'.umap');backup=R/'Saved/Backups'/(mp.stem+'_BeforeL2PaintedSky.umap');assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
 sky=next((a for a in actors if a.get_actor_label()=='Pilot_PastelSky'),None) if pilot else None
 if sky is None:
  sky=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,7000,0));sky.set_actor_label('L3_L2PaintedSky');sky.set_folder_path('L3/Art/Sky');sky.tags=[u.Name('L3_L2PaintedSky'),u.Name('VisualOnly'),u.Name('NoCollision')];sky.set_actor_scale3d(u.Vector(10000,10000,10000));c=sky.static_mesh_component;c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Sphere'));c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);sky.set_actor_enable_collision(False)
 c=sky.static_mesh_component;c.set_material(0,instance);c.set_cast_shadow(False);c.set_editor_property('disallow_nanite',True)
 assert not sky.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 for a in actors:
  now=fullsig(a);old=before[a.get_name()]
  if a==sky:
   now['materials']=old.get('materials')
  assert norm(now)==norm(old),a.get_actor_label()
 assert instances=={a.get_name()+':'+comp.get_name():comp.get_instance_count() for a in actors for comp in a.get_components_by_class(u.InstancedStaticMeshComponent)};assert ed.save_current_level()
 records.append(dict(map=path,sky_actor=sky.get_name(),sky_label=sky.get_actor_label(),protected_existing_actors=len(actors),new_actors=0 if pilot else 1,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),gameplay_collision_text_light_and_exposure_preserved=True))
for p,h in protected.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
assert hashlib.sha256(sourcefile.read_bytes()).hexdigest()==sourcehash
report=dict(source=json.loads((O/'source.json').read_text()),material=parentpath,parent_material=source,dependencies=deps,new_texture_count=0,procedural_clouds=True,source_material_unchanged=True,protected_maps=protected,maps=records);reportfile.write_text(json.dumps(report,ensure_ascii=False,indent=2));(O/'cloud-shader.hlsl').write_text('\n\n'.join(custom));u.log('L3_L2_PAINTED_SKY_APPLIED_OK')
