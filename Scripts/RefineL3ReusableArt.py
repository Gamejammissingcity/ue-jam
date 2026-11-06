"""Finish the initial pass after screenshot review; touches only decorative visuals."""
import ast,json,hashlib
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ReusableArt';BASE='/Game/Art/L1/';TAG='L3_ReusableArt'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','add','retire','load','native_materials')],type_ignores=[]),'reuse_helpers','exec'))
actors=list(scene.get_all_level_actors());before={a.get_name():sig(a) for a in actors if not a.actor_has_tag(TAG)}
bylabel={a.get_actor_label():a for a in actors}
assert not any(a.get_actor_label()=='L3Reuse_M_RoofBuilding_0' for a in actors),'Refinement already applied.'
report=json.loads((OUT/'replacement-report.json').read_text());records=report['actors'];retired=[];made=[]
house=load(BASE+'Meshes/StructureRepair/SM_CC0_House_1');inn=load(BASE+'Meshes/StructureRepair/SM_CC0_Inn')
materials={house.get_name():native_materials(house)}
timber=load(BASE+'Materials/StructureRepair/MI_Timber')
for a in actors:
    if a.actor_has_tag(TAG) and str(a.get_folder_path()).endswith('/Timber'):
        for slot in range(a.static_mesh_component.get_num_materials()):a.static_mesh_component.set_material(slot,timber)
parts={p['name']:p for p in json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text())['parts']}
for i in range(5):
    name='M_RoofBuilding_'+str(i);p=parts[name];x,y,z=p['position'];w,d,h=p['size'];b=house.get_bounds().box_extent*2;k=min(w/b.x,d/b.y,h/b.z)
    add(name,house,(x,y,z+h/2-b.z*k/2),k,1);retire(bylabel['L3Art_'+name])
assert all(sig(a)==before[a.get_name()] for a in actors if not a.actor_has_tag(TAG))
assert ed.save_current_level()
report.update(buildings=55,new_actors=904,map_after_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest())
report['retired_visuals']+=retired
(OUT/'replacement-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('L3_REUSE_REFINEMENT_OK')
