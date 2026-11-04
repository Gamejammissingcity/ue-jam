import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
d=json.loads((r/'SourceArt/L2/BuildingStyle/color-variation-report.json').read_text());src=(r/'Scripts/UnifyL2BuildingStyle.py').read_text();exec(src[src.index('def vec'):src.index('actors=list')]);actors=list(sub.get_all_level_actors())
assert {a.get_name():signature(a) for a in actors}==d['protected']
cs={(a.get_name(),c.get_name()):c for a in actors for c in a.get_components_by_class(u.StaticMeshComponent)}
for name,component,slot,path in d['changes']:assert cs[(name,component)].get_material(slot).get_path_name()==path,(name,component,slot)
master=u.load_asset('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure');lib=u.MaterialEditingLibrary
code=lambda m:sorted(set(e.get_editor_property('code') for e in lib.get_material_expressions(m) if isinstance(e,u.MaterialExpressionCustom)))
assert code(master)==code(u.load_asset('/Game/Art/L1/Materials/StructureRepair/M_PaintedStructure'))
(r/'SourceArt/L2/BuildingStyle/color-variation-reload.json').write_text(json.dumps(dict(palette_count=len(d['styles']),slots=len(d['changes']),style_component_instance_counts=d['style_component_instance_counts'],shader_matches_l1=True,geometry_and_collision_unchanged=True),indent=2));u.log('L2_COLORS_RELOAD_OK')
capture=(r/'Artifacts/CaptureL2Village.py').read_text(encoding='utf-8-sig');prefix=capture[:capture.index('views=')];suffix=capture[capture.index('index=0'):]
views=[('L2Colors_Pharmacy',(-1100,420,230),(500,450,350)),('L2Colors_Street',(-2200,2400,240),(1600,2500,220)),('L2Colors_Overview',(-3600,-4300,3300),(0,0,200)),('L2Colors_Facades',(-1800,-1700,300),(-400,-2800,500))]
exec(prefix+suffix,globals())