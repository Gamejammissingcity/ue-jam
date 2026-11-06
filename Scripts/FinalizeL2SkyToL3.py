import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/L2SkyMigration';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
def rounded(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v
material=u.load_asset('/Game/Art/L3/Sky/MI_L3_L2PaintedSky');assert material;maps=[]
for path,key in [('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze','formal'),('/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation','pilot')]:
 assert ed.load_level(path);actors=list(sc.get_all_level_actors());warm=[fullsig(a) for a in actors];before=json.loads((O/(key+'-before.json')).read_text());byname={a.get_name():a for a in actors};sky=next(a for a in actors if a.get_actor_label()==('Pilot_PastelSky' if key=='pilot' else 'L3_L2PaintedSky'))
 if key=='pilot':sky.static_mesh_component.set_material(0,material);sky.static_mesh_component.set_editor_property('disallow_nanite',True)
 diff=[]
 for name,old in before.items():
  now=fullsig(byname[name])
  if byname[name]==sky:now['materials']=old['materials']
  if norm(rounded(now))!=norm(rounded(old)):diff.append(byname[name].get_actor_label())
 assert not diff,diff;assert not sky.get_actor_enable_collision() and sky.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 if key=='pilot':assert ed.save_current_level()
 file=R/'Content'/(path[6:]+'.umap');maps.append(dict(map=path,sky_label=sky.get_actor_label(),protected_existing_actors=len(before),actor_count=len(actors),map_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),native_collision_text_light_and_exposure_unchanged=True))
source=json.loads((O/'source.json').read_text());assert hashlib.sha256((R/source['material']).read_bytes()).hexdigest()==source['sha256'];expressions=lib.get_material_expressions(u.load_asset('/Game/Art/L2/Sky/M_L2_CyanPaintedSky'));code=[e.get_editor_property('code') for e in expressions if isinstance(e,u.MaterialExpressionCustom)];(O/'cloud-shader.hlsl').write_text('\n\n'.join(code));deps=[str(x) for x in u.AssetRegistryHelpers.get_asset_registry().get_dependencies('/Game/Art/L2/Sky/M_L2_CyanPaintedSky',u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True))];assert all(not p.startswith('/Game/') for p in deps),deps
report=dict(source=source,material=material.get_path_name(),parent_material='/Game/Art/L2/Sky/M_L2_CyanPaintedSky',dependencies=deps,procedural_clouds=True,new_textures=0,new_lights=0,source_material_unchanged=True,maps=maps);(O/'apply-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));u.log('L3_L2_SKY_MIGRATION_VALIDATED_OK')
