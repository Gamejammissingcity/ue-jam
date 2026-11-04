"""Create PRG-L2-02's UI crosshair and cloud countdown-ring materials.

This edits only two dedicated materials, backs up existing versions, and does not
load or save maps. Progress is supplied by AWML2CloudDirector at runtime.
"""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil

import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
OUTPUT = ROOT / 'Artifacts' / 'UIHandoffMaterials'
BACKUP = ROOT / 'Backups' / ('UIHandoffMaterials-' + datetime.now().strftime('%Y%m%d-%H%M%S'))
DEST = '/Game/UI/Materials'
OUTPUT.mkdir(parents=True, exist_ok=True)
BACKUP.mkdir(parents=True, exist_ok=True)
assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
materials = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
report = {'task': 'PRG-L2-02', 'maps_touched': False, 'backup': str(BACKUP), 'materials': []}


def expression(material, cls, x, y):
    return materials.create_material_expression(material, cls, x, y)


def build(name, code, ring=False):
    path = DEST + '/' + name
    disk = ROOT / 'Content/UI/Materials' / (name + '.uasset')
    previous = None
    if disk.is_file():
        previous = hashlib.sha256(disk.read_bytes()).hexdigest()
        shutil.copy2(disk, BACKUP / disk.name)
    material = unreal.load_asset(path) if assets.does_asset_exist(path) else None
    if material is None:
        material = tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())
    assert isinstance(material, unreal.Material), path
    materials.delete_all_material_expressions(material)
    material.set_editor_property('material_domain', unreal.MaterialDomain.MD_UI)
    material.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property('two_sided', True)

    uv = expression(material, unreal.MaterialExpressionTextureCoordinate, -600, 0)
    color = expression(material, unreal.MaterialExpressionVectorParameter, -350, -190)
    color.set_editor_property('parameter_name', 'Color')
    color.set_editor_property('default_value', unreal.LinearColor(.5,.8,1,1) if ring else unreal.LinearColor(.98,.97,.9,1))
    opacity = expression(material, unreal.MaterialExpressionCustom, -200, 100)
    opacity.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    inputs = []
    for name in (['UV','Progress'] if ring else ['UV']):
        pin = unreal.CustomInput()
        pin.set_editor_property('input_name', name)
        inputs.append(pin)
    opacity.set_editor_property('inputs', inputs)
    opacity.set_editor_property('code', code)
    assert materials.connect_material_expressions(uv, '', opacity, 'UV')
    if ring:
        progress = expression(material, unreal.MaterialExpressionScalarParameter, -600, 230)
        progress.set_editor_property('parameter_name', 'Progress')
        progress.set_editor_property('default_value', 1.0)
        assert materials.connect_material_expressions(progress, '', opacity, 'Progress')
    assert materials.connect_material_property(color, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert materials.connect_material_property(opacity, '', unreal.MaterialProperty.MP_OPACITY)
    materials.delete_unused_expressions(material)
    materials.recompile_material(material)
    assert assets.save_loaded_asset(material)
    assert material.get_editor_property('material_domain') == unreal.MaterialDomain.MD_UI
    assert material.get_editor_property('blend_mode') == unreal.BlendMode.BLEND_TRANSLUCENT
    assert materials.get_material_property_input_node(material, unreal.MaterialProperty.MP_OPACITY)
    report['materials'].append({'path':path,'previous_sha256':previous,
                               'sha256':hashlib.sha256(disk.read_bytes()).hexdigest(),
                               'parameters':['Color','Progress'] if ring else ['Color'],
                               'domain':'UserInterface','blend':'Translucent'})


build('M_UI_Crosshair', '''
float2 p=abs(UV-float2(.5,.5));
float horizontal=smoothstep(.08,.11,p.x)*(1-smoothstep(.28,.32,p.x))*(1-smoothstep(.022,.045,p.y));
float vertical=smoothstep(.08,.11,p.y)*(1-smoothstep(.28,.32,p.y))*(1-smoothstep(.022,.045,p.x));
return saturate(horizontal+vertical);
''')
build('M_UI_CloudRing', '''
float2 p=UV-float2(.5,.5);
float radius=length(p);
float ring=smoothstep(.395,.41,radius)*(1-smoothstep(.445,.46,radius));
// Start at twelve o'clock; the remaining arc proceeds clockwise in UV space.
float angle=frac(atan2(p.x,-p.y)/6.28318530718+1.0);
float remaining=1.0-smoothstep(saturate(Progress)-.003,saturate(Progress)+.003,angle);
return ring*(.14+.86*remaining);
''', ring=True)

(OUTPUT/'materials-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
unreal.log('WM_HANDOFF_HUD_MATERIALS_OK')
