import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level(MAP);actors=list(sc.get_all_level_actors());labels={a.get_actor_label():a for a in actors};reports=json.loads((O/'apply-report.json').read_text());assert not reports[MAP].get('archive_choice_reach_checked');plan=json.loads((O/'layout-plan.json').read_text());touched=[]
for label in ['L3ArchiveInterior_ChoiceMarket_Board','L3ArchiveInterior_ChoiceMarket_Post','L3ArchiveInterior_Text_ChoiceMarket']:
 a=labels[label];a.set_actor_location(a.get_actor_location()-u.Vector(100,0,0),False,False);touched.append(a)
for name in ['ChoiceWest','ChoiceEast','ChoiceMarket']:
 board=labels['L3ArchiveInterior_'+name+'_Board'];text=labels['L3ArchiveInterior_Text_'+name];bo,be=board.get_actor_bounds(False);to,te=text.get_actor_bounds(False);p=text.get_actor_location();text.set_actor_location(p+u.Vector(bo.x-to.x,bo.y-be.y-2-to.y,bo.z-to.z),False,False);touched.append(text);node=next(a for a in actors if isinstance(a,u.WML3Point) and str(a.get_editor_property('id'))==name);n=node.get_actor_location();assert ((bo.x-n.x)**2+(bo.y-n.y)**2)**.5<300
for a in touched:
 p=a.get_actor_location();entry=next(x for x in plan if x['object']==a.get_name());entry['position']=[p.x,p.y,p.z]
for row in reports[MAP]['changes']:
 if row['kind']=='archive_choice' and row['id']=='ChoiceMarket':row['offset']=[220,0]
assert ed.save_current_level();(O/'layout-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));reports[MAP].update(archive_choice_reach_checked=True,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest());(O/'apply-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));u.log('ARCHIVE_CHOICE_LAYOUT_REACH_OK')
