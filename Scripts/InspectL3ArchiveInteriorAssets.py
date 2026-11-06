import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L3/ArchiveInterior'
paths=['/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicMoonRune','/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicWaterRune','/Game/Art/L2/RemainingProps/Meshes/SM_CloudCheckpointCompass','/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_1','/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_2','/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_4','/Game/Art/L2/Quaternius/Meshes/Village/SM_DoorFrame_Flat_WoodDark','/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001','/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_2_001']
rows=[]
for p in paths:
 m=u.load_asset(p);assert m,p;b=m.get_bounds()
 mats=[m.get_material(i).get_path_name() if m.get_material(i) else None for i in range(len(m.static_materials))]
 assert all(mats),(p,mats)
 rows.append(dict(path=p,size=list((b.box_extent*2).to_tuple()),origin=list(b.origin.to_tuple()),materials=mats))
(out/'asset-audit.json').write_text(json.dumps(rows,indent=2))
u.log('ARCHIVE_INTERIOR_ASSETS_OK')
