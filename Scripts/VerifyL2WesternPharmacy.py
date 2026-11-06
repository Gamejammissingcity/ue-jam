import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());out=r/'SourceArt/L2/WesternPharmacy';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sc.get_all_level_actors());d=json.loads((out/'report.json').read_text())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();v=dict(p=[round(x,4) for x in p.to_tuple()],q=[q.pitch,q.yaw,q.roll],s=[round(x,4) for x in s.to_tuple()],tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision())
 if isinstance(a,u.StaticMeshActor):v.update(mesh=a.static_mesh_component.static_mesh.get_path_name() if a.static_mesh_component.static_mesh else '',materials=[m.get_path_name() if m else '' for m in a.static_mesh_component.get_materials()])
 return v
by={a.get_name():a for a in aa}
for name,v in d['protected'].items():assert name in by and sig(by[name])==v,name
props=[a for a in aa if a.actor_has_tag('L2WesternPharmacy')];assert len(props)==31,len(props)
for a in props:
 assert not a.get_actor_enable_collision(),a.get_actor_label();c=a.static_mesh_component;assert all(c.get_material(i) for i in range(c.get_num_materials())),a.get_actor_label()
 p,e=a.get_actor_bounds(False)
 # Existing service stock is west of the staircase lane or mounted on the east wall.
 assert not (p.x-e.x<1520 and p.x+e.x>1340 and p.y-e.y<112 and p.y+e.y>-770 and p.z-e.z<540),a.get_actor_label()
for i in range(6):
 a=next(a for a in aa if a.get_actor_label()=='L2Interior_BackStock'+str(i));p,e=a.get_actor_bounds(False);assert abs((p.z-e.z)-221.4)<.01
for rec in d['added']:
 a=next(a for a in aa if a.get_actor_label()==rec['label']);rec['after']=sig(a)
d.update(reload_verified=True,protected_actor_count=len(d['protected']),decor_prop_count=len(props),stair_lane_clear=True,new_collision_count=0,final_placement_verified=True);(out/'report.json').write_text(json.dumps(d,indent=2));u.log('L2_WESTERN_VERIFY_OK')
