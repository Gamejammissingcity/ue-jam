import unreal as u
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();m=u.load_asset('/Game/Art/L2/UserPack/Fountain/PENQUAN');t=u.AssetExportTask();t.object=m;t.filename=str(r/'SourceArt/L2/UserPack/FountainPreview.obj');t.automated=True;t.prompt=False;t.replace_identical=True;t.exporter=u.StaticMeshExporterOBJ();assert u.Exporter.run_asset_export_task(t);u.log('FOUNTAIN_EXPORTED')
