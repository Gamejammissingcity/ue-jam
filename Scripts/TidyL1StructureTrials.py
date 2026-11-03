"""Remove only this repair's superseded trial boards after successful deck replacement."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir()).resolve();out=root/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
original=json.loads((out/'protected-before.json').read_text(encoding='utf-8'))
detail=json.loads((out/'detail-refinement.json').read_text(encoding='utf-8'));expected=set(detail['retired_trial_planks'])
targets=[a for a in scene.get_all_level_actors() if a.get_name() in expected]
assert len(targets)==150,len(targets)
for a in targets:
    assert a.get_name() not in original and a.actor_has_tag('L1StructureRepair') and not a.actor_has_tag('GameplayCollisionProxy')
    assert a.get_actor_label().startswith(('Repair_Bridge_East_','Repair_Bridge_West_','Repair_Bridge_Memory_'))
    assert not a.get_actor_enable_collision() and not a.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('visible')
for a in targets:assert scene.destroy_actor(a)
assert ed.save_current_level()
detail['trial_board_actors_removed']=150
(out/'detail-refinement.json').write_text(json.dumps(detail,indent=2),encoding='utf-8')
unreal.log('L1_STRUCTURE_TRIALS_REMOVED_OK')
