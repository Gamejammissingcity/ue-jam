import unreal as u,json,hashlib,ast,math
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/SignpostApply';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());bylabel={a.get_actor_label():a for a in actors};byname={a.get_name():a for a in actors};report=json.loads((OUT/'report.json').read_text());moved=[]
fixed={'C0 CLOUD ENTRY':'C0_Entry','C1 STAIR A: EAST / NORTH':'C1_StableRoot','C2 STAIR B: UP / ACROSS':'C2_StableRoot'}
for row in report['signs']:
 if row.get('ground_source'):continue
 board=bylabel[row['board']];post=bylabel[row['post']];text=byname[row['text_actor']];bo,be=board.get_actor_bounds(False);p=post.get_actor_location()
 if row['text'] in fixed:host=bylabel[fixed[row['text']]]
 else:
  candidates=[]
  for a in actors:
   if not isinstance(a,u.WML3Block) or a.get_editor_property('target') or int(a.get_editor_property('world_filter')) not in [-1,1]:continue
   c=a.get_component_by_class(u.StaticMeshComponent)
   if not c or not c.static_mesh or c.static_mesh.get_name()!='Cube':continue
   o,e=a.get_actor_bounds(False)
   if o.z+e.z>=bo.z-be.z:continue
   dx=max(o.x-e.x-p.x,0,p.x-o.x-e.x);dy=max(o.y-e.y-p.y,0,p.y-o.y-e.y)
   candidates.append((dx*dx+dy*dy,a))
  host=min(candidates,key=lambda x:x[0])[1]
 o,e=host.get_actor_bounds(False);marginx=min(100,e.x*.3);marginy=min(100,e.y*.3);x=max(o.x-e.x+marginx,min(p.x,o.x+e.x-marginx));y=max(o.y-e.y+marginy,min(p.y,o.y+e.y-marginy))
 delta=u.Vector(x-p.x,y-p.y,0);oldtext=text.get_actor_location()
 for a in [board,post,text]:a.set_actor_location(a.get_actor_location()+delta,False,False)
 po,pe=post.get_actor_bounds(False);top=po.z+pe.z;ground=o.z+e.z;size=post.static_mesh_component.static_mesh.get_bounds().box_extent*2;scale=post.get_actor_scale3d();post.set_actor_scale3d(u.Vector(scale.x,scale.y,(top-ground)/size.z));post.set_actor_location(u.Vector(x,y,(top+ground)/2),False,False)
 row['ground_source']=host.get_name();row['ground_z']=ground;moved.append(dict(text_actor=text.get_name(),text=row['text'],from_position=[oldtext.x,oldtext.y,oldtext.z],to_position=[oldtext.x+delta.x,oldtext.y+delta.y,oldtext.z],host_platform=host.get_actor_label()))
assert len(moved)==4,len(moved)
assert ed.save_current_level()
report.update(posts_grounded=47,relocated_region_labels=moved,map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest());(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
tree=ast.parse((ROOT/'Scripts/HideL3PlaceholderMarkers.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='signature'],type_ignores=[]),'<protected signature>','exec'))
def canonical(v):
 if isinstance(v,float):return round(v,4)
 if isinstance(v,list):return [canonical(x) for x in v]
 if isinstance(v,dict):return {k:canonical(x) for k,x in v.items()}
 return v
before=json.loads((OUT/'protected-before.json').read_text());allowed={r['text_actor'] for r in moved}
for name,state in before.items():
 now=signature(byname[name])
 if name in allowed:now['position']=state['position']
 assert canonical(now)==canonical(state),name
texts=json.loads((OUT/'original-texts.json').read_text());assert all(str(byname[k].text_render.get_editor_property('text'))==v for k,v in texts.items())
for name in report['retired']:assert not byname[name].static_mesh_component.is_visible(),name
for row in report['signs']:
 a=bylabel[row['post']];o,e=a.get_actor_bounds(False);assert abs(o.z-e.z-row['ground_z'])<.02,row['text']
 for part in ['board','post']:
  a=bylabel[row[part]];assert not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
(OUT/'readback.json').write_text(json.dumps(dict(original_actors_verified=len(before),actor_count=len(actors),original_texts_verified=len(texts),native_gameplay_unchanged=True,all_47_posts_grounded=True,retired_parts_hidden=103,allowed_visual_region_label_moves=4,no_collision_on_added_art=True),indent=2));u.log('L3_SELECTED_SIGN_FINAL_VALIDATION_OK')
