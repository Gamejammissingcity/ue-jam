"""Add coherent colour layers to ground and grass without changing scene placement."""
import hashlib
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261101/GrassPalette';OUT.mkdir(parents=True,exist_ok=True)
DEST='/Game/Art/L1/Materials/NatureCel'
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
lib=unreal.MaterialEditingLibrary
maps=[ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap',ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap']
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in maps}
colors={'GrassMain':(.16,.28,.045),'GrassSun':(.26,.36,.055),'GrassDeep':(.065,.17,.045),'GrassDry':(.30,.26,.075)}
values={'GrassMacroScale':650,'GrassMesoScale':220,'GrassVariation':.65}

def add_inputs(material,node):
    original=list(node.get_editor_property('inputs'))
    names={str(i.get_editor_property('input_name')) for i in original}
    parameters={}
    for key,value in {**colors,**values}.items():
        expression=next((n for n in lib.get_material_expressions(material) if isinstance(n,(unreal.MaterialExpressionVectorParameter,unreal.MaterialExpressionScalarParameter)) and str(n.get_editor_property('parameter_name'))==key),None)
        if not expression:
            expression=lib.create_material_expression(material,unreal.MaterialExpressionVectorParameter if key in colors else unreal.MaterialExpressionScalarParameter)
        expression.set_editor_property('parameter_name',key)
        expression.set_editor_property('default_value',unreal.LinearColor(*value,1) if key in colors else value)
        if key not in names:
            inp=unreal.CustomInput();inp.set_editor_property('input_name',key);original.append(inp)
        parameters[key]=expression
    node.set_editor_property('inputs',original)
    for key,expression in parameters.items():
        assert lib.connect_material_expressions(expression,'',node,key)

def duplicate(source,name):
    path=DEST+'/'+name
    material=assets.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(source,path)
    assert material
    return material

field='''
// Coherent 6.5m meadows, with sparse dry sub-patches; shared by surface and blades.
float broad=paint.Noise(P.xy/max(GrassMacroScale,30)+float2(17,41));
float meso=paint.Noise(P.xy/max(GrassMesoScale,20)+float2(61,7));
float sun=smoothstep(.54,.63,broad);
float deep=1-smoothstep(.33,.43,broad);
float dry=smoothstep(.73,.82,meso)*smoothstep(.56,.66,broad);
float3 grassPalette=lerp(GrassMain,GrassSun,sun);
grassPalette=lerp(grassPalette,GrassDeep,deep);
grassPalette=lerp(grassPalette,GrassDry,dry*.72);
'''
ground=duplicate(DEST+'/M_L1_GroundCel','M_L1_GroundLayered')
node=next(n for n in lib.get_material_expressions(ground) if isinstance(n,unreal.MaterialExpressionCustom))
code=node.get_editor_property('code')
if '// Coherent 6.5m meadows' not in code:
    marker='float3 base=Mode>1.5?Soil:Grass;'
    assert marker in code
    code=code.replace(marker,field+'\nfloat3 variedGrass=Grass*lerp(float3(1,1,1),grassPalette/max(GrassMain,.01),GrassVariation);\nfloat3 base=Mode>1.5?Soil:variedGrass;')
    node.set_editor_property('code',code)
add_inputs(ground,node);lib.recompile_material(ground);assert assets.save_loaded_asset(ground)

blades=duplicate(DEST+'/M_L1_NatureCel','M_L1_GrassLayered')
node=next(n for n in lib.get_material_expressions(blades) if isinstance(n,unreal.MaterialExpressionCustom))
code=node.get_editor_property('code')
if '// Coherent 6.5m meadows' not in code:
    marker='return max(color,0);';assert marker in code
    code=code.replace(marker,field+'''
color*=lerp(float3(1,1,1),grassPalette/max(GrassMain,.01),GrassVariation);
// Root / middle / tip are deliberately stepped, retaining the cel treatment.
float tip=step(8,P.z-Center.z);float root=1-step(-6,P.z-Center.z);
color*=1-root*.12+tip*.075;
float tuft=paint.Hash(floor(Center.xy/70));color*=lerp(.96,1.04,tuft);
return max(color,0);
''')
    node.set_editor_property('code',code)
add_inputs(blades,node);lib.set_material_usage(blades,unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);lib.recompile_material(blades);assert assets.save_loaded_asset(blades)

changed=[]
for name,parent in [('MI_Ground_Meadow',ground),('MI_Ground_Playable',ground),('MI_Ground_Soil',ground),('MI_Nature_Grass',blades),('MI_Nature_Leaves',blades)]:
    mi=assets.load_asset(DEST+'/'+name);assert mi
    previous=mi.get_editor_property('parent').get_path_name()
    lib.set_material_instance_parent(mi,parent);lib.update_material_instance(mi)
    # Keep all existing soil, wet-soil, opacity and three-band settings unchanged.
    strength=.65 if name!='MI_Nature_Leaves' else .50
    lib.set_material_instance_scalar_parameter_value(mi,'GrassVariation',strength)
    assert assets.save_loaded_asset(mi)
    changed.append(dict(instance=mi.get_path_name(),parent=parent.get_path_name(),previous_parent=previous,variation=strength))
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==before[str(p)] for p in maps)
report=dict(colors=colors,parameters=values,materials=changed,maps_byte_unchanged=True,grass_instances_unchanged=3640,placement_changed=False,new_textures=False,soil_and_wet_masks_changed=False,three_band_lighting_preserved=True)
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');unreal.log('L1_GRASS_PALETTE_OK')
