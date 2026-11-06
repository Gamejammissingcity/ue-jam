"""Visual assembly pass: align plaques by rendered bounds; never move gameplay actors."""
import unreal as u,json,ast,re,math,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/VisualLayout';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze';signrows=json.loads((R/'SourceArt/L3/SignpostApply/report.json').read_text())['signs'];mirrorrows=json.loads((R/'SourceArt/L3/RemainingReuse/report.json').read_text())['mirror_groups'];env=json.loads((R/'SourceArt/L3/L2Environment/report.json').read_text())['records'];reportfile=O/'apply-report.json';allreports=json.loads(reportfile.read_text()) if reportfile.exists() else {}
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
def rounded(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v

def protected_state(state,reference,allow):
 state=json.loads(json.dumps(state))
 if allow:
  for key in ['position','rotation','scale']:state[key]=reference[key]
  for c,old in zip(state['components'],reference['components']):
   for key in ['relative_location','relative_scale']:c[key]=old[key]
 return norm(rounded(state))==norm(rounded(reference))

assert ed.load_level(MAP);actors=list(sc.get_all_level_actors());byname={a.get_name():a for a in actors};labels={a.get_actor_label():a for a in actors}
if MAP not in allreports:
 warm=[fullsig(a) for a in actors];before={a.get_name():fullsig(a) for a in actors};(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False));texts={a.get_name():str(a.text_render.get_editor_property('text')) for a in actors if isinstance(a,u.TextRenderActor)};(O/'texts-before.json').write_text(json.dumps(texts,ensure_ascii=False));instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)};(O/'instance-counts-before.json').write_text(json.dumps(instances))
 mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeVisualLayout.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
 allowed=set();changes=[];checks=[];used=set()
 def moved(a):allowed.add(a.get_name())
 def center(a,p):
  v=a.get_actor_location()
  if isinstance(a,u.TextRenderActor):a.set_actor_location(v+u.Vector(0,0,.001),False,False);a.set_actor_location(v,False,False)
  o,e=a.get_actor_bounds(False);v=a.get_actor_location();a.set_actor_location(u.Vector(v.x+p[0]-o.x,v.y+p[1]-o.y,v.z+p[2]-o.z),False,False);moved(a)
 def meshfit(a,p,size):
  b=a.static_mesh_component.static_mesh.get_bounds().box_extent*2;a.set_actor_rotation(u.Rotator(),False);a.set_actor_scale3d(u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z));center(a,p)
 def hidepost(post):post.static_mesh_component.set_visibility(False,False);post.static_mesh_component.set_cast_shadow(False);moved(post)
 def textsize(text):
  size=text.text_render.get_text_world_size();return max(20,size.x),max(20,size.z)
 def plaque(board,text,p,width=None):
  tw,th=textsize(text);w=max(120,tw+36) if width is None else width
  if tw>w-20:
   text.text_render.set_world_size(text.text_render.get_editor_property('world_size')*(w-22)/tw);tw,th=textsize(text)
  h=max(58,th+18);assert tw<=w-19,(text.get_actor_label(),tw,w)
  meshfit(board,p,(w,8,h));center(text,(p[0],p[1]-6,p[2]));bo,be=board.get_actor_bounds(False);to,te=text.get_actor_bounds(False);assert abs(bo.x-to.x)<.1 and abs(bo.z-to.z)<.1;checks.append(dict(label=text.get_actor_label(),text_width=tw,board_width=w,centered=True));return w,h
 # Fourteen outdoor mirrors plus two archive mirrors: title on lintel, seal on left post.
 for g in mirrorrows+[dict(name='ArchiveReturn',archive=True),dict(name='M9',archive=True)]:
  name=g['name'];archive=g.get('archive',False);prefix=('L3ArchiveInterior_' if archive else 'L3ReuseProps_')+name;frame=labels[prefix+'_Frame'];rune=labels[prefix+'_Rune'];fo,fe=frame.get_actor_bounds(False);top=fo.z+fe.z
  if archive:board=labels[prefix+'_Board'];text=labels['L3ArchiveInterior_Text_'+name];post=None
  else:
   row=next(r for r in signrows if r['text']==name);board=labels[row['board']];post=labels[row['post']];text=byname[row['text_actor']];used.add(row['text_actor'])
  tw,th=textsize(text);width=min(fe.x*2-28,max(150,tw+36));h=max(58,th+18);plaque(board,text,(fo.x,fo.y-fe.y-5,top-h/2+3),width)
  ro,rune_extent=rune.get_actor_bounds(False);center(rune,(fo.x-fe.x+25,fo.y-fe.y-12,top-h-rune_extent.z-18))
  if post:hidepost(post)
  changes.append(dict(kind='mirror',id=name,frame_center=[fo.x,fo.y],nameplate=board.get_actor_label(),old_standalone_post_hidden=bool(post)))
 # Checkpoint labels stay near their native compass, with clearance from mirror structures.
 for row in signrows:
  if not re.fullmatch(r'CP\d+',row['text']):continue
  text=byname[row['text_actor']];board=labels[row['board']];post=labels[row['post']];old=text.get_actor_location();nodes=[a for a in actors if isinstance(a,u.WML3Point) and str(a.get_editor_property('id'))==row['text']];node=min(nodes,key=lambda a:(a.get_actor_location()-old).size_squared()) if hasattr(u.Vector,'size_squared') else min(nodes,key=lambda a:sum((getattr(a.get_actor_location(),k)-getattr(old,k))**2 for k in ['x','y','z']));p=node.get_actor_location();ground=row['ground_z'];world=0 if row['world']=='Reality' else 1;host=byname.get(row.get('ground_source',''));ho,he=host.get_actor_bounds(False) if host else (p,u.Vector(1000,1000,1000));tw,th=textsize(text);width=max(140,tw+36);height=max(58,th+18)
  options=[(-180,-140),(180,-140),(-260,-180),(260,-180),(0,-320),(-320,0),(320,0),(-220,180),(220,180),(0,340),(-400,-140),(400,-140)];valid=[]
  for dx,dy in options:
   x,y=p.x+dx,p.y+dy
   if not(ho.x-he.x+60<x<ho.x+he.x-60 and ho.y-he.y+60<y<ho.y+he.y-60):continue
   near=[m for m in mirrorrows if (m['world']=='Reality')==(world==0) and abs(m['center'][2]-ground)<160]
   clearance=min([math.hypot(x-m['center'][0],y-m['center'][1]) for m in near]+[99999])
   if clearance<225:continue
   blocked=False
   for r in env:
    if r['world']!=world or abs(r['z']-ground)>160 or not(r['kind'].startswith('Tree') or r['kind']=='Rock'):continue
    radius=max(r['size'][0],r['size'][1])*(.25 if r['kind'].startswith('Tree') else .4)+25
    if math.hypot(x-r['x'],y-r['y'])<radius:blocked=True;break
   if not blocked:valid.append((x,y,clearance))
  assert valid,('No safe checkpoint label position',row['text'],p);x,y,clearance=valid[0];z=ground+230;plaque(board,text,(x,y,z),width);meshfit(post,(x,y+12,(ground+z)/2),(18,14,z-ground));used.add(row['text_actor']);changes.append(dict(kind='checkpoint',id=row['text'],center=[x,y,z],native_center=[p.x,p.y,p.z],nearest_mirror_cm=clearance))
 # Mount labels below the seven target emblems instead of a second freestanding pole.
 for row in signrows:
  if row['text'] not in ['N1','N2','N3','StairA','StairB','AnchorA','AnchorB']:continue
  target=next(a for a in actors if isinstance(a,u.WML3Block) and str(a.get_editor_property('id'))==row['text']);p=target.get_actor_location();board=labels[row['board']];text=byname[row['text_actor']];plaque(board,text,(p.x,p.y-47,p.z-108));hidepost(labels[row['post']]);used.add(row['text_actor']);changes.append(dict(kind='target_label',id=row['text']))
 # Center the remaining region/direction/lever/exit lettering by actual bounds.
 for row in signrows:
  if row['text_actor'] in used:continue
  board=labels[row['board']];post=labels[row['post']];text=byname[row['text_actor']];bo,be=board.get_actor_bounds(False);tw,th=textsize(text);w=max(tw+36,be.x*2) if row['type']=='A' else max(140,tw+36);h=max(58,th+18);meshfit(board,(bo.x,bo.y,bo.z),(w,8,h));center(text,(bo.x-(w*.08 if row['type']=='A' else 0),bo.y-6,bo.z));po,pe=post.get_actor_bounds(False);ground=row.get('ground_z',po.z-pe.z);meshfit(post,(bo.x,bo.y+12,(ground+bo.z)/2),(max(16,pe.x*2),14,bo.z-ground));changes.append(dict(kind='other_sign',id=row['text']))
 # Move archive choice plaques sideways so the actual echo vessels remain unobscured.
 for name,dx,dy in [('ChoiceWest',-250,-120),('ChoiceEast',250,-120),('ChoiceMarket',220,0)]:
  for suffix in ['_Board','_Post']:
   a=labels['L3ArchiveInterior_'+name+suffix];a.set_actor_location(a.get_actor_location()+u.Vector(dx,dy,0),False,False);moved(a)
  a=labels['L3ArchiveInterior_Text_'+name];a.set_actor_location(a.get_actor_location()+u.Vector(dx,dy,0),False,False);moved(a);changes.append(dict(kind='archive_choice',id=name,offset=[dx,dy]))
 # Verify every native actor and every original collision/interaction field is preserved.
 for a in actors:assert protected_state(fullsig(a),before[a.get_name()],a.get_name() in allowed),a.get_actor_label()
 assert all(str(byname[k].text_render.get_editor_property('text'))==v for k,v in texts.items())
 assert instances=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
 plan=[]
 for a in actors:
  if a.get_name() not in allowed:continue
  p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();old=before[a.get_name()]['position'];c=a.get_component_by_class(u.StaticMeshComponent);plan.append(dict(object=a.get_name(),label=a.get_actor_label(),old_position=old,position=[p.x,p.y,p.z],rotation=[r.pitch,r.yaw,r.roll],scale=[s.x,s.y,s.z],text_world_size=a.text_render.get_editor_property('world_size') if isinstance(a,u.TextRenderActor) else None,visible=c.is_visible() if c else None,shadow=c.get_editor_property('cast_shadow') if c else None))
 (O/'layout-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));assert ed.save_current_level();allreports[MAP]=dict(changes=changes,checks=checks,moved_visual_actors=len(allowed),protected_original_actors=len(actors),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),native_collision_interaction_text_and_instances_preserved=True);reportfile.write_text(json.dumps(allreports,ensure_ascii=False,indent=2))
else:plan=json.loads((O/'layout-plan.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
# Apply the same visual-only assembly plan to both isolated lighting pilots.
for path in ['/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Baseline','/Game/WaterMirrorTown/Levels/Tests/L3_SoftLighting_Animation']:
 if path in allreports:continue
 assert ed.load_level(path);sample=list(sc.get_all_level_actors());samplelabels={a.get_actor_label():a for a in sample};file=R/'Content'/(path[6:]+'.umap');backup=R/'Saved/Backups'/(path.rsplit('/',1)[-1]+'_BeforeVisualLayout.umap');assert not backup.exists() or backup.read_bytes()==file.read_bytes();shutil.copy2(file,backup);applied=[]
 for row in plan:
  a=samplelabels.get(row['label'])
  if not a:continue
  a.set_actor_location(u.Vector(*row['position']),False,False);a.set_actor_rotation(u.Rotator(pitch=row['rotation'][0],yaw=row['rotation'][1],roll=row['rotation'][2]),False);a.set_actor_scale3d(u.Vector(*row['scale']));c=a.get_component_by_class(u.StaticMeshComponent)
  if c:c.set_visibility(row['visible'],False);c.set_cast_shadow(row['shadow'])
  if isinstance(a,u.TextRenderActor) and row.get('text_world_size'):a.text_render.set_world_size(row['text_world_size'])
  applied.append(row['label'])
 assert ed.save_current_level();allreports[path]=dict(applied_visual_actors=applied,map_sha256=hashlib.sha256(file.read_bytes()).hexdigest());reportfile.write_text(json.dumps(allreports,ensure_ascii=False,indent=2))
u.log('L3_VISUAL_LAYOUT_OK')
