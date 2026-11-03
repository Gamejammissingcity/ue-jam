"""Give the new background river stable matte shading and broad meadow patches."""
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
lib=unreal.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
folder='/Game/Art/L1/Materials/OpenValley'
waterpath=folder+'/M_Valley_MatteWater'
water=unreal.load_asset(waterpath) if assets.does_asset_exist(waterpath) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Valley_MatteWater',folder,unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(water)
water.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
water.set_editor_property('two_sided',True)
color=lib.create_material_expression(water,unreal.MaterialExpressionConstant3Vector)
color.set_editor_property('constant',unreal.LinearColor(.035,.078,.083,1))
eye=lib.create_material_expression(water,unreal.MaterialExpressionEyeAdaptation)
divide=lib.create_material_expression(water,unreal.MaterialExpressionDivide)
assert lib.connect_material_expressions(color,'',divide,'A')
assert lib.connect_material_expressions(eye,'',divide,'B')
assert lib.connect_material_property(divide,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
lib.recompile_material(water);assert assets.save_loaded_asset(water)
groundpath=folder+'/MI_Valley_Meadow'
ground=unreal.load_asset(groundpath) if assets.does_asset_exist(groundpath) else assets.duplicate_asset('/Game/Art/L1/Materials/NatureCel/MI_Ground_Meadow',groundpath)
lib.set_material_instance_scalar_parameter_value(ground,'PatchSizeCm',2400)
lib.set_material_instance_vector_parameter_value(ground,'GrassColor',unreal.LinearColor(.145,.245,.055,1))
lib.update_material_instance(ground);assert assets.save_loaded_asset(ground)
ground_parent_path=folder+'/M_Valley_BroadMeadow'
ground_parent=unreal.load_asset(ground_parent_path) if assets.does_asset_exist(ground_parent_path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Valley_BroadMeadow',folder,unreal.Material,unreal.MaterialFactoryNew())
lib.delete_all_material_expressions(ground_parent)
ground_parent.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
ground_parent.set_editor_property('two_sided',True)
pos=lib.create_material_expression(ground_parent,unreal.MaterialExpressionWorldPosition)
shader=lib.create_material_expression(ground_parent,unreal.MaterialExpressionCustom)
shader.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
item=unreal.CustomInput();item.set_editor_property('input_name','P');shader.set_editor_property('inputs',[item])
shader.set_editor_property('code','''
struct FValleyPaint {
 float Hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
 float Noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
};
FValleyPaint paint;float n=paint.Noise(P.xy/2600);
float3 c=lerp(float3(.135,.235,.057),float3(.153,.253,.055),smoothstep(.30,.42,n));
c=lerp(c,float3(.178,.268,.065),smoothstep(.64,.72,n));
return lerp(c,float3(.205,.275,.15),smoothstep(25000,125000,length(P.xy))*.50);
''')
assert lib.connect_material_expressions(pos,'',shader,'P')
eye_ground=lib.create_material_expression(ground_parent,unreal.MaterialExpressionEyeAdaptation)
div_ground=lib.create_material_expression(ground_parent,unreal.MaterialExpressionDivide)
assert lib.connect_material_expressions(shader,'',div_ground,'A')
assert lib.connect_material_expressions(eye_ground,'',div_ground,'B')
assert lib.connect_material_property(div_ground,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
lib.recompile_material(ground_parent);assert assets.save_loaded_asset(ground_parent)
ground=ground_parent
updates=[]
for a in scene.get_all_level_actors():
    if not a.actor_has_tag('L1OpenValley'):continue
    label=a.get_actor_label();c=a.get_component_by_class(unreal.StaticMeshComponent)
    if label.startswith('OpenValley_River_'):c.set_material(0,water)
    elif label.startswith('OpenValley_Bank_'):c.set_material(0,ground)
    else:continue
    origin,extent=a.get_actor_bounds(False)
    updates.append(dict(actor=a.get_name(),label=label,material=c.get_material(0).get_path_name(),origin=[origin.x,origin.y,origin.z],extent=[extent.x,extent.y,extent.z]))
assert len(updates)==6
foundation=next((a for a in scene.get_all_level_actors() if a.get_actor_label()=='OpenValley_DistantGroundSupport'),None)
if not foundation:
    foundation=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-250))
    foundation.set_actor_label('OpenValley_DistantGroundSupport');foundation.set_folder_path('L1_ArtTest/19_OpenValley/bank')
    foundation.tags=[unreal.Name('L1OpenValley'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
    foundation.set_actor_scale3d(unreal.Vector(5000,5000,1))
    c=foundation.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Plane'))
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);foundation.set_actor_enable_collision(False);c.set_cast_shadow(False)
foundation.get_component_by_class(unreal.StaticMeshComponent).set_material(0,ground)
assert ed.save_current_level()
(OUT/'surface-refinement.json').write_text(json.dumps(dict(updates=updates,original_river_material_unchanged=True,collision_unchanged=True,background_ground_support=dict(label=foundation.get_actor_label(),height_cm=-250,extent_cm=250000)),indent=2),encoding='utf-8')
unreal.log('L1_VALLEY_SURFACES_OK')
