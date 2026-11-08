"""Replace only L3 node titles/body text; back up and verify geometry and mechanics."""
from pathlib import Path
import unreal as u,json,hashlib,shutil,datetime,re
root=Path(u.Paths.project_dir()).resolve();data=json.loads((root/'Content/Narrative/L3Copy.json').read_text(encoding='utf-8'));out=root/'Saved/L3CopyReview';out.mkdir(parents=True,exist_ok=True)
level=root/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=root/'Saved/Backups'/('L3_BeforeNarrative_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.umap');backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(level,backup)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=level}
def signature(a):
 value={'class':a.get_class().get_name(),'transform':str(a.get_actor_transform()),'tags':[str(t) for t in a.tags],'collision':a.get_actor_enable_collision()}
 if isinstance(a,u.WMNode):
  for key in ['id','kind','world_filter','requires_flag','sets_flag','destination_world','safe_point','cp_index','arrival_yaw','b_arrival_third']:
   try:value[key]=str(a.get_editor_property(key))
   except:pass
 value['meshes']=[]
 for c in a.get_components_by_class(u.StaticMeshComponent):value['meshes'].append((c.get_name(),c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled()),[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())]))
 return json.loads(re.sub(r"0x[0-9a-fA-F]+", "PTR", json.dumps(value)))
actors=sc.get_all_level_actors();before={a.get_name():signature(a) for a in actors};changed=[]
for a in actors:
 if not isinstance(a,u.WMNode):continue
 key=str(a.get_editor_property('id'))
 if key not in data['nodes']:continue
 row=data['nodes'][key];a.set_editor_property('display_name',row['title_zh'])
 if row['zh']:a.set_editor_property('text',row['zh'])
 changed.append(key)
assert set(changed)==set(data['nodes']),set(data['nodes'])-set(changed)
assert before=={a.get_name():signature(a) for a in sc.get_all_level_actors()}
assert ed.save_current_level()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for a in sc.get_all_level_actors():
 if isinstance(a,u.WMNode):
  key=str(a.get_editor_property('id'));row=data['nodes'].get(key)
  if row:assert str(a.get_editor_property('display_name'))==row['title_zh'] and (not row['zh'] or str(a.get_editor_property('text'))==row['zh'])
(out/'apply-report.json').write_text(json.dumps({'changed_nodes':changed,'backup':str(backup),'geometry_mechanics_unchanged':True,'other_maps_unchanged':True,'reload_verified':True},ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_COPY_APPLY_OK '+str(len(changed)))
