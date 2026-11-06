import unreal as u,json,hashlib,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/ColorConsistency';out.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
aa=list(sc.get_all_level_actors())
def signature(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();rows=[]
 for c in a.get_components_by_class(u.StaticMeshComponent):rows.append([c.get_name(),c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled()),c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1])
 return [*[round(v,4) for v in [*p.to_tuple(),q.pitch,q.yaw,q.roll,*s.to_tuple()]],a.get_actor_enable_collision(),[str(t) for t in a.tags],rows]
protected={a.get_name():signature(a) for a in aa};seal_before={}
for a in aa:
 if isinstance(a,u.WML2CloudPiece):
  for c in a.get_components_by_class(u.StaticMeshComponent):
   if c.component_has_tag('L2PotionLabelFinal') or c.component_has_tag('L2PotionTarget'):seal_before[a.get_name()+'/'+c.get_name()]=[m.get_path_name() if m else '' for m in c.get_materials()]
matrecords=[]
for path,desat,gain,vine in [('/Game/Art/L2/Quaternius/Materials/M_Props_MI_Trim_Furniture',.30,.90,False),('/Game/Art/L2/Quaternius/Materials/M_Village_MI_WoodTrim',.25,.90,False),('/Game/Art/L2/Quaternius/Materials/M_Village_MI_Vine',.42,.85,True),('/Game/Art/L2/Atmosphere/M_Haze_M_Village_MI_Vine',.42,.85,True),('/Game/Art/L2/UserPack/Materials/M_WellAtlas',.12,1.0,False)]:
 m=u.load_asset(path);assert m,path;file=r/('Content/'+path.removeprefix('/Game/')+'.uasset');backup=out/(m.get_name()+'.before.uasset')
 if not backup.exists():shutil.copy2(file,backup)
 if 'L2PaletteDesaturation' not in [str(n) for n in lib.get_scalar_parameter_names(m)]:
  src=lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR);assert src,path
  ds=lib.create_material_expression(m,u.MaterialExpressionDesaturation,300,0);fraction=lib.create_material_expression(m,u.MaterialExpressionScalarParameter,0,250);fraction.set_editor_property('parameter_name','L2PaletteDesaturation');fraction.set_editor_property('default_value',desat)
  lib.connect_material_expressions(src,'RGB' if isinstance(src,u.MaterialExpressionTextureSample) else '',ds,'');lib.connect_material_expressions(fraction,'',ds,'Fraction')
  mul=lib.create_material_expression(m,u.MaterialExpressionMultiply,550,0);bright=lib.create_material_expression(m,u.MaterialExpressionScalarParameter,300,250);bright.set_editor_property('parameter_name','L2PaletteBrightness');bright.set_editor_property('default_value',gain);lib.connect_material_expressions(ds,'',mul,'A');lib.connect_material_expressions(bright,'',mul,'B');lib.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
 if vine:
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True);m.set_editor_property('opacity_mask_clip_value',.33)
  sample=lib.create_material_expression(m,u.MaterialExpressionTextureSample,-300,450);sample.texture=u.load_asset('/Game/Art/L2/Quaternius/Textures/Village/T_VineLeaf_png');assert sample.texture;lib.connect_material_property(sample,'A',u.MaterialProperty.MP_OPACITY_MASK)
 rough=lib.get_material_property_input_node(m,u.MaterialProperty.MP_ROUGHNESS)
 if not rough:rough=lib.create_material_expression(m,u.MaterialExpressionConstant,500,500);lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
 if isinstance(rough,u.MaterialExpressionConstant):rough.r=.95
 lib.recompile_material(m);assert ae.save_loaded_asset(m,only_if_is_dirty=False);matrecords.append(dict(path=path,desaturation=desat,brightness=gain,foliage_alpha_fixed=vine))
# Keep leaf geometry and use the same muted foliage family as L1/L2 trees.
herbpath='/Game/Art/L2/ColorConsistency/MI_HerbMuted';herb=u.load_asset(herbpath) if ae.does_asset_exist(herbpath) else ae.duplicate_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Leaves',herbpath);assert herb
params={str(n) for n in lib.get_vector_parameter_names(herb)}
for name,col in {'BrightColor':(.22,.30,.19),'MiddleColor':(.12,.19,.12),'DarkColor':(.06,.10,.07),'GrassSun':(.22,.30,.19),'GrassMain':(.12,.19,.12),'GrassDeep':(.06,.10,.07),'GrassDry':(.27,.26,.15)}.items():
 if name in params:lib.set_material_instance_vector_parameter_value(herb,name,u.LinearColor(*col,1))
lib.update_material_instance(herb);assert ae.save_loaded_asset(herb,only_if_is_dirty=False)
wood=u.load_asset('/Game/Art/L2/UserPack/Materials/MI_StairWarmWood');glass=u.load_asset('/Game/Art/L2/Detail/Materials/MI_ExteriorMirrorGlass');log=u.load_asset('/Game/Art/L1/Supplement/Materials/Cel/MI_L1Supp_Cel_M_TreeLog');assert wood and glass and log
changes=[]
for a in aa:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  for i in range(c.get_num_materials()):
   old=c.get_material(i)
   if not old:continue
   new=herb if old.get_path_name()=='/Game/Art/Quaternius/Nature/Materials/M_Leaves.M_Leaves' else log if old.get_path_name()=='/Game/Art/L1/Supplement/Materials/MI_L1Supp_M_TreeLog.MI_L1Supp_M_TreeLog' else wood if a.get_actor_label()=='L2Pack_LeverHandle' and old.get_name()=='M_Detail_DarkWood' else glass if a.get_actor_label()=='L2Final_ReturnMirrorGlass' else None
   if new and new!=old:c.set_material(i,new);changes.append(dict(actor=a.get_actor_label(),component=c.get_name(),slot=i,before=old.get_path_name(),after=new.get_path_name()))
assert all(signature(a)==protected[a.get_name()] for a in sc.get_all_level_actors() if a.get_name() in protected)
for a in aa:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  key=a.get_name()+'/'+c.get_name()
  if key in seal_before:assert [m.get_path_name() if m else '' for m in c.get_materials()]==seal_before[key]
assert ed.save_current_level();report=dict(materials=matrecords,slot_changes=changes,protected=protected,seal_materials_unchanged=True,doctor_placeholder_preserved=True,lighting_unchanged=True,reload_verified=False);(out/'report.json').write_text(json.dumps(report,indent=2));assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
aa=list(sc.get_all_level_actors());assert all(signature(a)==protected[a.get_name()] for a in aa if a.get_name() in protected)
for rec in changes:
 a=next(a for a in aa if a.get_actor_label()==rec['actor'] and any(c.get_name()==rec['component'] and c.get_material(rec['slot']) and c.get_material(rec['slot']).get_path_name()==rec['after'] for c in a.get_components_by_class(u.StaticMeshComponent)));assert a
report['reload_verified']=True;(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_COLOR_CONSISTENCY_OK materials=%d slots=%d'%(len(matrecords),len(changes)))
