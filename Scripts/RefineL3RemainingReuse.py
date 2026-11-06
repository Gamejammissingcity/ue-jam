import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RemainingReuse';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');labels={a.get_actor_label():a for a in sc.get_all_level_actors()};report=json.loads((O/'report.json').read_text());changed=[]
for g in report['mirror_groups']:
 frame=labels['L3ReuseProps_'+g['name']+'_Frame'];rune=labels['L3ReuseProps_'+g['name']+'_Rune'];fo,fe=frame.get_actor_bounds(False);ro,re=rune.get_actor_bounds(False);p=rune.get_actor_location();bottom=fo.z+fe.z-35;rune.set_actor_location(u.Vector(p.x,g['center'][1]-60,p.z+bottom-ro.z+re.z),False,False);changed.append(g['name'])
 for row in report['actors']:
  if row['label']==rune.get_actor_label():row['bottom']=bottom
assert ed.save_current_level();report['refinement']='Water emblems mounted against the front of the timber lintel; no floating gap.';report['map_sha256']=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest();(O/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));u.log('REMAINING_REUSE_EMBLEMS_MOUNTED_OK')
