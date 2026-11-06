import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/TownBaseFinish';O.mkdir(parents=True,exist_ok=True)
rows=[]
for p in ['/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone']+['/Game/Art/Quaternius/Nature/Meshes/SM_Rock_Medium_'+str(i) for i in [1,2,3]]:
 m=u.load_asset(p);assert m;b=m.get_bounds();rows.append(dict(path=p,origin=list(b.origin.to_tuple()),size=list((b.box_extent*2).to_tuple()),materials=[m.get_material(i).get_path_name() if m.get_material(i) else None for i in range(len(m.static_materials))]))
api=dict(actor=[n for n in dir(u.Actor) if 'component' in n.lower() and ('add' in n.lower() or 'finish' in n.lower())],component=[n for n in dir(u.HierarchicalInstancedStaticMeshComponent) if 'register' in n or 'instance' in n and 'add' in n]);result=dict(meshes=rows,api=api)
sc=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
result['bases']=[]
for a in sc.get_all_level_actors():
 if a.get_actor_label().endswith('TownFoundation'):
  o,e=a.get_actor_bounds(False);result['bases'].append(dict(name=a.get_name(),label=a.get_actor_label(),center=list(o.to_tuple()),size=list((e*2).to_tuple()),tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision()))
(O/'assets.json').write_text(json.dumps(result,indent=2));u.log('TOWN_BASE_ASSET_INSPECT_OK '+json.dumps(result))
