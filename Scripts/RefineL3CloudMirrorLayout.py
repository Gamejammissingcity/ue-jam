import unreal as u,json,hashlib,ast,re,math
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';assert ed.load_level(MAP);actors=list(sc.get_all_level_actors());labels={a.get_actor_label():a for a in actors};reports=json.loads((O/'apply-report.json').read_text());assert not reports[MAP].get('cloud_pair_refined')
plan=json.loads((O/'layout-plan.json').read_text());original=json.loads((O/'protected-before.json').read_text());touched=[]
def move(a,delta):a.set_actor_location(a.get_actor_location()+delta,False,False);touched.append(a)
for name,offset in [('M8',(-100,100)),('Shortcut',(100,-100))]:
 delta=u.Vector(offset[0],offset[1],0);row=next(r for r in json.loads((R/'SourceArt/L3/SignpostApply/report.json').read_text())['signs'] if r['text']==name)
 for a in actors:
  if a.get_actor_label().startswith('L3ReuseProps_'+name+'_') or a.get_actor_label() in ['L3Art_'+name+'_Water',row['board']]:move(a,delta)
 move(next(a for a in actors if a.get_name()==row['text_actor']),delta)
 native=next(a for a in actors if isinstance(a,u.WML3Point) and str(a.get_editor_property('id'))==name);water=labels['L3Art_'+name+'_Water'];p=water.get_actor_location();n=native.get_actor_location();extent=native.get_editor_property('extent');assert math.hypot(p.x-n.x,p.y-n.y)<145 and abs(p.x-n.x)<extent.x-30 and abs(p.y-n.y)<extent.y-30,(name,p,n,extent)
 # Verify every visible rim and frame foot remains over the stable platform.
 floor=labels['C3_M8Stable'];fo,fe=floor.get_actor_bounds(False)
 for a in touched:
  if a.get_actor_label().startswith('L3ReuseProps_'+name+'_'):
   ao,ae=a.get_actor_bounds(False);assert ao.x-ae.x>fo.x-fe.x and ao.x+ae.x<fo.x+fe.x and ao.y-ae.y>fo.y-fe.y and ao.y+ae.y<fo.y+fe.y,a.get_actor_label()
 reports[MAP]['changes'].append(dict(kind='close_mirror_pair',id=name,visual_offset=list(offset),native_interaction_unchanged=True,new_visual_center=[p.x,p.y],within_original_interaction_extent=True))
row=next(r for r in json.loads((R/'SourceArt/L3/SignpostApply/report.json').read_text())['signs'] if r['text']=='CP7');board=labels[row['board']];o,e=board.get_actor_bounds(False);delta=u.Vector(37700-o.x,5300-o.y,0)
for a in [board,labels[row['post']],next(a for a in actors if a.get_name()==row['text_actor'])]:move(a,delta)
for row in reports[MAP]['changes']:
 if row['kind']=='checkpoint' and row['id']=='CP7':row['center']=[37700,5300,3035];row['nearest_mirror_cm']=math.hypot(37900-37700,4900-5300)
for a in touched:
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();c=a.get_component_by_class(u.StaticMeshComponent);entry=next((x for x in plan if x['object']==a.get_name()),None)
 if not entry:
  entry=dict(object=a.get_name(),label=a.get_actor_label(),old_position=original[a.get_name()]['position']);plan.append(entry)
 entry.update(position=[p.x,p.y,p.z],rotation=[r.pitch,r.yaw,r.roll],scale=[s.x,s.y,s.z],text_world_size=a.text_render.get_editor_property('world_size') if isinstance(a,u.TextRenderActor) else None,visible=c.is_visible() if c else None,shadow=c.get_editor_property('cast_shadow') if c else None)
for a in actors:
 if isinstance(a,(u.WML3Point,u.WML3Block,u.WML3TargetVisual)):assert a.get_name() not in {x.get_name() for x in touched}
assert ed.save_current_level();(O/'layout-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));reports[MAP].update(cloud_pair_refined=True,moved_visual_actors=len(plan),map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest());(O/'apply-report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));u.log('CLOUD_MIRROR_PAIR_LAYOUT_OK')
