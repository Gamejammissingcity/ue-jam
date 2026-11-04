"""Complete PRG-L1-07 materials while preserving the existing mechanism actors."""
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
OUTPUT = ROOT / 'Artifacts' / 'L1Handoff'
BACKUP = ROOT / 'Backups' / ('L1Handoff-' + datetime.now().strftime('%Y%m%d-%H%M%S'))
OUTPUT.mkdir(parents=True, exist_ok=True)
BACKUP.mkdir(parents=True, exist_ok=True)
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
materials = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
DEST = '/Game/WaterMirrorTown/Core/C02/Materials'
STYLE = '/Game/Art/L1/Materials/StructureRepair'
MAP = '/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge'


def disk_path(asset_path):
    return ROOT / 'Content' / (asset_path.removeprefix('/Game/') + '.uasset')


def backup(asset_path):
    source = disk_path(asset_path)
    if source.exists():
        target = BACKUP / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def node(material, cls, name=None):
    expression = materials.create_material_expression(material, cls)
    if name:
        expression.set_editor_property('parameter_name', name)
    return expression


def connect(source, output, target, input_name):
    assert materials.connect_material_expressions(source, output, target, input_name)


def custom(material, code, input_names):
    expression = node(material, unreal.MaterialExpressionCustom)
    expression.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = []
    for name in input_names:
        entry = unreal.CustomInput()
        entry.set_editor_property('input_name', name)
        inputs.append(entry)
    expression.set_editor_property('inputs', inputs)
    expression.set_editor_property('code', code)
    return expression


def snapshot(actor):
    def vector(value):
        return [round(float(getattr(value, axis)), 6) for axis in ('x', 'y', 'z')]

    def transform(value):
        # UObject/UStruct repr contains transient memory addresses; hash values only.
        rotation = value.rotation
        return {'translation': vector(value.translation), 'scale': vector(value.scale3d),
                'rotation': [round(float(getattr(rotation, axis)), 6) for axis in ('x', 'y', 'z', 'w')]}

    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    parent = actor.get_attach_parent_actor()
    return {
        'label': actor.get_actor_label(),
        'transform': transform(actor.get_actor_transform()),
        'tags': [str(tag) for tag in actor.tags],
        'collision': actor.get_actor_enable_collision(),
        'hidden': actor.get_editor_property('hidden'),
        'parent': parent.get_name() if parent else None,
        'component': None if not component else {
            'transform': transform(component.get_relative_transform()),
            'mesh': component.static_mesh.get_path_name() if component.static_mesh else None,
            'collision_mode': str(component.get_collision_enabled()),
            'collision_profile': str(component.get_collision_profile_name()),
            'mobility': str(component.get_editor_property('mobility')),
            'visible': component.get_editor_property('visible'),
        },
    }


def signature_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',', ':')).encode('utf-8')).hexdigest()


def emissive_expressions(material):
    """Visit the connected graph; old authoring left unused duplicate Custom nodes."""
    output = materials.get_material_property_input_node(material, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert output, 'Painted material has no emissive output'
    reachable, pending = {}, [output]
    while pending:
        expression = pending.pop()
        if not expression or expression.get_path_name() in reachable:
            continue
        reachable[expression.get_path_name()] = expression
        pending.extend(materials.get_inputs_for_material_expression(material, expression))
    return list(reachable.values())


# Normal maps are copied so the original import and its other consumers remain intact.
normal_path = DEST + '/T_SluiceNormal'
backup(normal_path)
normal = unreal.load_asset(normal_path)
if not normal:
    normal = assets.duplicate_asset('/Game/Art/L1/Textures/T_L1_shuizha_normal', normal_path)
assert normal
normal.set_editor_property('srgb', False)
normal.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
assert assets.save_loaded_asset(normal)

# Optional detail preserves the existing painted material when NormalStrength is zero.
master_path = STYLE + '/M_PaintedStructure'
backup(master_path)
master = unreal.load_asset(master_path)
assert master
expressions = emissive_expressions(master)
existing = [e for e in expressions if isinstance(e, unreal.MaterialExpressionScalarParameter)
            and str(e.get_editor_property('parameter_name')) == 'NormalStrength']
if not existing:
    lighting = [e for e in expressions if isinstance(e, unreal.MaterialExpressionCustom)
                and 'float band=' in e.get_editor_property('code')]
    assert len(lighting) == 1, 'Unexpected painted structure shader graph'
    sample = node(master, unreal.MaterialExpressionTextureSampleParameter2D, 'NormalTexture')
    sample.set_editor_property('texture', unreal.load_asset('/Engine/EngineMaterials/DefaultNormal'))
    sample.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    strength = node(master, unreal.MaterialExpressionScalarParameter, 'NormalStrength')
    strength.set_editor_property('default_value', 0.0)
    blend = custom(master, 'return normalize(lerp(float3(0,0,1), N, saturate(Strength)));', ['N', 'Strength'])
    connect(sample, 'RGB', blend, 'N')
    connect(strength, '', blend, 'Strength')
    world_normal = node(master, unreal.MaterialExpressionTransform)
    world_normal.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT)
    world_normal.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    connect(blend, '', world_normal, '')
    connect(world_normal, '', lighting[0], 'N')
    materials.recompile_material(master)
    assert assets.save_loaded_asset(master)

gate_path = STYLE + '/MI_Gate'
backup(gate_path)
gate = unreal.load_asset(gate_path)
assert gate
materials.set_material_instance_texture_parameter_value(gate, 'NormalTexture', normal)
materials.set_material_instance_scalar_parameter_value(gate, 'NormalStrength', 0.2)
materials.update_material_instance(gate)
assert assets.save_loaded_asset(gate)

flow_path = DEST + '/M_ChannelFlow'
backup(flow_path)
flow = unreal.load_asset(flow_path)
if not flow:
    flow = tools.create_asset('M_ChannelFlow', DEST, unreal.Material, unreal.MaterialFactoryNew())
    assert flow
    flow.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    position = node(flow, unreal.MaterialExpressionWorldPosition)
    clock = node(flow, unreal.MaterialExpressionTime)
    color = custom(flow, 'float ripple=sin(P.y*.04-T*3)*.12; return float3(.035,.19,.22)*(1+ripple);', ['P', 'T'])
    connect(position, '', color, 'P')
    connect(clock, '', color, 'T')
    eye = node(flow, unreal.MaterialExpressionEyeAdaptation)
    exposed = node(flow, unreal.MaterialExpressionDivide)
    connect(color, '', exposed, 'A')
    connect(eye, '', exposed, 'B')
    assert materials.connect_material_property(exposed, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    materials.recompile_material(flow)
    assert assets.save_loaded_asset(flow)

bindings = {
    'SluiceGate': gate,
    'WaterWheel': unreal.load_asset(STYLE + '/MI_Wheel'),
    'WaterChannel': unreal.load_asset(STYLE + '/MI_Water'),
    'FlowFeedback': flow,
}
assert all(bindings.values())
assert editor.load_level(MAP)
original = list(actors.get_all_level_actors())
before = {a.get_name(): snapshot(a) for a in original}
before_hash = signature_hash(before)
by_label = {a.get_actor_label(): a for a in original}
assert all(name in by_label for name in bindings), sorted(set(bindings) - set(by_label))
map_path = ROOT / 'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
shutil.copy2(map_path, BACKUP / map_path.name)
preview_path = ROOT / 'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap'
preview_hash = hashlib.sha256(preview_path.read_bytes()).hexdigest()
changed = []
for label, material in bindings.items():
    component = by_label[label].get_component_by_class(unreal.StaticMeshComponent)
    assert component and component.get_num_materials() == 1, label
    old = component.get_material(0)
    component.set_material(0, material)
    changed.append({'actor': label, 'before': old.get_path_name() if old else None,
                    'after': material.get_path_name()})
after = {a.get_name(): snapshot(a) for a in actors.get_all_level_actors()}
assert before == after, 'Actor layout/tags/collision unexpectedly changed'
assert editor.save_current_level()
assert hashlib.sha256(preview_path.read_bytes()).hexdigest() == preview_hash
report = {'task': 'PRG-L1-07', 'formal_map': MAP, 'bindings': changed,
          'gate_normal_strength': 0.2, 'layout_tags_collision_unchanged': True,
          'actor_count': len(before), 'layout_hash_before': before_hash,
          'layout_hash_after': signature_hash(after),
          'preview_map_sha256': preview_hash,
          'preview_map_file_unchanged': True, 'backup': str(BACKUP),
          'runtime_validation': 'pending',
          'flow_behavior': 'Existing Flow tag controls visibility after opening the gate and across worlds.'}
(OUTPUT / 'materials-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
unreal.log('WM_L1_HANDOFF_MATERIALS_OK')
