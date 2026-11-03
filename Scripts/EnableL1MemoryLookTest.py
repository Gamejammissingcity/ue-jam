"""Enable the opt-in memory look in the art test only; leave formal maps alone."""
import hashlib
import json
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir()).resolve()
out=root/'SourceArt/L1/TGJ_L1_20261101/MemoryLook';out.mkdir(parents=True,exist_ok=True)
formal=root/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
before=hashlib.sha256(formal.read_bytes()).hexdigest()
editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert editor.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
director=next(a for a in scene.get_all_level_actors() if isinstance(a,unreal.WMDirector))
director.set_editor_property('use_memory_look',True)
assert editor.save_current_level()
assert hashlib.sha256(formal.read_bytes()).hexdigest()==before
(out/'configuration.json').write_text(json.dumps(dict(test_map='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration',opt_in=True,fade_seconds=.65,reality_filter_weight=0,memory_filter_weight=1,memory_saturation=.85,memory_vignette=.30,preserve_authored_lights=True,preserve_exposure=True,formal_sha256=before,formal_unchanged=True,ui_reference_flag='-WMMemoryLookUIReview',corrected='2026-11-02: reality uses authored scene settings; only memory enables camera filter'),indent=2),encoding='utf-8')
unreal.log('L1_MEMORY_LOOK_ENABLED')
