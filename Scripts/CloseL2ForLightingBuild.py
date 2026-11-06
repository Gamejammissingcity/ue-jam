import unreal as u,json
from pathlib import Path
maps=list(u.EditorLoadingAndSavingUtils.get_dirty_map_packages());assets=list(u.EditorLoadingAndSavingUtils.get_dirty_content_packages());assert not maps and not assets,([x.get_name() for x in maps],[x.get_name() for x in assets])
(Path(u.Paths.project_dir())/'SourceArt/L2/RetroSunFill/editor-restart-check.json').write_text(json.dumps(dict(dirty_maps=0,dirty_assets=0,safe_to_restart=True)))
u.SystemLibrary.quit_editor()
