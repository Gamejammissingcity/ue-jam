"""Final visual placement corrections; do not modify any original actor."""
import ast,json,hashlib,re
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveInterior'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'base','exec'))
tree=ast.parse((ROOT/'Scripts/ApplyL3ArchiveInterior.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('fullsig','norm')],type_ignores=[]),'helpers','exec'))
actors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors}
for name in ['L3ArchiveInterior_MapLegend_Board','L3ArchiveInterior_Text_MapLegend']:
 a=bylabel[name];assert a.actor_has_tag('L3_ArchiveInterior');p=a.get_actor_location()
 assert p.y>5270,name
 a.set_actor_location(u.Vector(p.x,p.y-55,p.z),False,False)
for name in ['ArchiveReturn','M9']:
 a=bylabel['L3ArchiveInterior_'+name+'_Rune'];assert a.actor_has_tag('L3_ArchiveInterior')
 p=a.get_actor_location();a.set_actor_location(u.Vector(p.x,p.y,p.z+120),False,False)
before=json.loads((OUT/'protected-before.json').read_text(encoding='utf-8'))
assert all(norm(fullsig(a))==norm(before[a.get_name()]) for a in actors if a.get_name() in before)
assert ed.save_current_level()
report=json.loads((OUT/'report.json').read_text(encoding='utf-8'))
for row in report['actors']:
 a=bylabel[row['label']];row['position']=xyz(a.get_actor_location())
report['refinement']='Map legend moved inside back wall; water emblems moved above mirror nameplates.'
report['after_map_sha256']=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('ARCHIVE_INTERIOR_REFINEMENT_OK')
