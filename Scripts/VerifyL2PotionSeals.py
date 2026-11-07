import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');result=[]
for p in sub.get_all_level_actors():
 if not isinstance(p,u.WML2CloudPiece) or p.kind!=u.L2CloudKind.TARGET or p.index!=0:continue
 cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionLabelFinal')];assert len(cs)==3
 names=[c.static_mesh.get_name() for c in cs];assert sum('SM_CurvedPotionPaper_' in n for n in names)==1;assert 'SM_ScallopedWaxSeal' in names and 'SM_EmbossedFlowerSeal' in names
 assert all(str(c.get_collision_profile_name())=='NoCollision' for c in cs)
 result.append(str(p.id))
assert len(result)==7
(r/'SourceArt/L2/PotionSealRepair/verification.json').write_text(json.dumps(dict(reload_verified=True,targets=result,components=21,no_collision=True),indent=2));u.log('POTION_SEAL_VERIFY_OK')
