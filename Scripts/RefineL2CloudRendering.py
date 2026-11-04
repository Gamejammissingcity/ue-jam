"""Unify cloud surfaces with a clean cream crown and cool, softly filled underside."""
import unreal as u
from pathlib import Path
import json
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/CloudRendering';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors())
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-cream-clouds.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [list(p.to_tuple()),[r.pitch,r.yaw,r.roll],list(s.to_tuple()),a.get_actor_enable_collision(),[(c.get_name(),c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled()),list(c.get_world_location().to_tuple()),list(c.get_world_scale().to_tuple())) for c in a.get_components_by_class(u.StaticMeshComponent)]]
before={a.get_name():sig(a) for a in actors}
base='/Game/Art/L2/CloudRendering';tools=u.AssetToolsHelpers.get_asset_tools()
def material(name,translucent=False):
 path=base+'/'+name
 m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name,base,u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(m)
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if translucent else u.BlendMode.BLEND_OPAQUE)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
 m.set_editor_property('two_sided',translucent)
 normal=lib.create_material_expression(m,u.MaterialExpressionVertexNormalWS,-650,0)
 color=lib.create_material_expression(m,u.MaterialExpressionCustom,-350,0)
 color.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 inp=u.CustomInput();inp.set_editor_property('input_name','CloudNormal');color.set_editor_property('inputs',[inp])
 color.set_editor_property('code','float t=smoothstep(-0.25,0.8,normalize(CloudNormal).z); return lerp(float3(0.22,0.28,0.35),float3(0.30,0.285,0.255),t);')
 color.set_editor_property('description','Clean cream top / soft blue-gray underside; no surface noise')
 assert lib.connect_material_expressions(normal,'',color,'CloudNormal')
 assert lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
 fill=lib.create_material_expression(m,u.MaterialExpressionMultiply,0,170)
 fill.set_editor_property('const_b',4500)
 assert lib.connect_material_expressions(color,'',fill,'A')
 assert lib.connect_material_property(fill,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 for prop,val in [(u.MaterialProperty.MP_ROUGHNESS,.94),(u.MaterialProperty.MP_SPECULAR,.18)]+([(u.MaterialProperty.MP_OPACITY,.83)] if translucent else []):
  c=lib.create_material_expression(m,u.MaterialExpressionConstant);c.r=val;lib.connect_material_property(c,'',prop)
 lib.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m)
 return m
cream=material('M_CreamCloud');mist=material('M_CreamTimedCloud',True)
changed=[]
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or c.static_mesh.get_path_name()!='/Game/Art/L2/CloudSample/SM_CloudPlatformSample.SM_CloudPlatformSample':continue
  timed=isinstance(a,u.WML2CloudPiece) and a.kind==u.L2CloudKind.TIMED
  for i in range(max(1,len(c.static_mesh.static_materials))):c.set_material(i,mist if timed else cream)
  changed.append(dict(actor=a.get_actor_label(),component=c.get_name(),timed=timed))
assert len(changed)==28,len(changed)
assert all(sig(a)==before[a.get_name()] for a in actors),'Geometry or collision changed'
assert ls.save_current_level()
report=dict(cloud_surfaces=len(changed),timed_surfaces=sum(x['timed'] for x in changed),surface_noise='removed',cream_top=[.30,.285,.255],cool_underside=[.22,.28,.35],roughness=.94,specular=.18,geometry_and_collision_unchanged=True,local_mechanism_accents_unchanged=True,changed=changed,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_CREAM_CLOUDS_OK '+json.dumps(report))
