import unreal as u,json,hashlib,math
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';assert ed.load_level(MAP);actors=list(sc.get_all_level_actors());reports=json.loads((O/'apply-report.json').read_text());assert not reports[MAP].get('cloud_pair_focus_safe');plan=json.loads((O/'layout-plan.json').read_text());signs=json.loads((R/'SourceArt/L3/SignpostApply/report.json').read_text())['signs'];labels={a.get_actor_label():a for a in actors}
for name,correction,total in [('M8',(40,-100),(-100,100)),('Shortcut',(-40,100),(100,-100))]:
 row=next(r for r in signs if r['text']==name);touched=[a for a in actors if a.get_actor_label().startswith('L3ReuseProps_'+name+'_') or a.get_actor_label() in ['L3Art_'+name+'_Water',row['board']] or a.get_name()==row['text_actor']]
 for a in touched:
  a.set_actor_location(a.get_actor_location()+u.Vector(correction[0],correction[1],0),False,False);p=a.get_actor_location();entry=next(x for x in plan if x['object']==a.get_name());entry['position']=[p.x,p.y,p.z]
 node=next(a for a in actors if isinstance(a,u.WML3Point) and str(a.get_editor_property('id'))==name);p=labels['L3Art_'+name+'_Water'].get_actor_location();n=node.get_actor_location();distance=math.hypot(p.x-n.x,p.y-n.y);assert distance<145
 entry=next(x for x in reports[MAP]['changes'] if x['kind']=='close_mirror_pair' and x['id']==name);entry.update(visual_offset=list(total),new_visual_center=[p.x,p.y],visual_center_horizontal_distance_to_native_cm=distance,within_near_focus_radius_155cm=True)
for row in reports[MAP]['changes']:
 if row['kind']=='checkpoint' and row['id']=='CP7':row['nearest_mirror_cm']=math.hypot(37900-37700,4900-5300)
assert ed.save_current_level();(O/'layout-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));reports[MAP].update(cloud_pair_focus_safe=True,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest());(O/'apply-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));u.log('CLOUD_MIRROR_NEAR_FOCUS_SAFE_OK')
