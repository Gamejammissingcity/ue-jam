"""Hide obsolete visual markers only; never delete actors or change gameplay geometry."""
import unreal as u,json,hashlib,shutil
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/PlaceholderCleanup';OUT.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap'
backup=ROOT/'Saved/Backups/L3_BeforePlaceholderCleanup.umap';assert not backup.exists(),'Existing backup: inspect before repeating';shutil.copy2(mapfile,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
def signature(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
 d=dict(type=a.get_class().get_name(),position=[p.x,p.y,p.z],rotation=[r.pitch,r.yaw,r.roll],scale=[s.x,s.y,s.z],tags=[str(t) for t in a.tags],actor_collision=a.get_actor_enable_collision(),components=[])
 for c in a.get_components_by_class(u.StaticMeshComponent):
  d['components'].append(dict(name=c.get_name(),mesh=c.static_mesh.get_path_name() if c.static_mesh else None,collision=str(c.get_collision_enabled()),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]))
 for key in ['id','kind','world_filter','target','requires_flag','stair_group','orientation','timed','lifetime','extent','safe_point','destination_world','cp_index']:
  try:
   v=a.get_editor_property(key);d[key]=[v.x,v.y,v.z] if isinstance(v,u.Vector) else str(v)
  except Exception:pass
 return d
before={a.get_name():signature(a) for a in actors};hidden=[];kept=[]
for a in actors:
 c=a.get_component_by_class(u.StaticMeshComponent)
 if not c or not c.static_mesh or not c.is_visible():continue
 label=a.get_actor_label();mesh=c.static_mesh.get_path_name()
 if '/Engine/BasicShapes/' not in mesh:continue
 reason=None
 if a.get_class().get_name()=='StaticMeshActor':
  if label.startswith('Marker_') and c.static_mesh.get_name()=='Cube':reason='obsolete interaction floor marker'
  elif label.startswith('L3Art_') and label.endswith('_Crest') and c.static_mesh.get_name()=='Sphere':reason='obsolete portal crest sphere'
  elif label=='L3Art_Fountain_Finial':reason='proxy fountain finial sphere'
  elif label.startswith('DistantCloud_') and c.static_mesh.get_name()=='Cube':reason='proxy distant cloud block'
 if reason:
  hidden.append(dict(object=a.get_name(),label=label,mesh=mesh,reason=reason,previous_visibility=c.is_visible(),previous_cast_shadow=c.get_editor_property('cast_shadow')))
  c.set_visibility(False,False);c.set_cast_shadow(False)
 elif c.static_mesh.get_name()=='Sphere':kept.append(dict(label=label,type=a.get_class().get_name(),reason='functional target/recharge or mechanical pivot'))
assert hidden
after={a.get_name():signature(a) for a in sc.get_all_level_actors()};assert before==after,'Non-render state changed'
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2))
(OUT/'report.json').write_text(json.dumps(dict(hidden_count=len(hidden),hidden=hidden,preserved_spheres=kept,actor_count=len(actors),gameplay_collision_and_interaction_unchanged=True,L1_L2_maps_unchanged=True,backup=str(backup),map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('L3_PLACEHOLDER_CLEANUP_OK count='+str(len(hidden)))
