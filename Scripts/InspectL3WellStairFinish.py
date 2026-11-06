import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/WellStairFinish';O.mkdir(parents=True,exist_ok=True);m=u.load_asset('/Game/Art/L2/CloudRendering/M_CreamCloud');lib=u.MaterialEditingLibrary
rows=[]
for e in lib.get_material_expressions(m):
 d=dict(name=e.get_name(),type=e.get_class().get_name())
 for k in ['code','parameter_name','texture']:
  try:d[k]=str(e.get_editor_property(k))
  except Exception:pass
 rows.append(d)
(O/'cloud-material.json').write_text(json.dumps(rows,indent=2),encoding='utf8');u.log('CLOUD_MATERIAL_AUDIT_OK')
