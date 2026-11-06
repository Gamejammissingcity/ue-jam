"""Roll the approved cloud silhouette out to unconditional ordinary L2 platforms."""
import unreal as u
import json
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
ls=u.get_editor_subsystem(u.LevelEditorSubsystem); sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors())
pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)]
platforms=[a for a in pieces if a.kind==u.L2CloudKind.PLATFORM and str(a.requires_flag) in ('','None')]
assert len(platforms)>1
mesh=u.load_asset('/Game/Art/L2/CloudSample/SM_CloudPlatformSample')
mat=u.load_asset('/Game/Art/L2/CloudTrim/M_V4_Ivory')
assert mesh and mat,'Build the approved sample first'
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-cloud-rollout.umap'
backup.parent.mkdir(parents=True,exist_ok=True)
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def vec(v):return list(v.to_tuple())
def signature(a):
 c=a.mesh;r=a.get_actor_rotation()
 return dict(position=vec(a.get_actor_location()),rotation=[r.pitch,r.yaw,r.roll],scale=vec(a.get_actor_scale3d()),size=vec(a.size),mesh=c.static_mesh.get_path_name(),profile=str(c.get_collision_profile_name()),collision=str(c.get_collision_enabled()),enabled=a.get_actor_enable_collision(),kind=str(a.kind),requires=str(a.requires_flag),sets=str(a.sets_flag),duration=a.duration,delay=a.delay,motion=vec(a.motion),period=a.period,boost=a.boost,world=a.world_filter,index=a.index)
before={str(a.id):signature(a) for a in pieces}
ids={str(a.id) for a in platforms}
for a in actors:
 label=a.get_actor_label()
 if a.actor_has_tag('L2CloudRollout') or a.actor_has_tag('L2CloudSample') or any(label.startswith('CloudTrim_'+id+'_') and 'Direction' not in label for id in ids):
  sub.destroy_actor(a)
created=[]
for p in platforms:
 assert p.size.x>0 and p.size.y>0 and p.world_filter==1
 p.mesh.set_visibility(False,False)
 a=sub.spawn_actor_from_class(u.StaticMeshActor,p.get_actor_location()+u.Vector(0,0,p.size.z/2-30),p.get_actor_rotation())
 a.set_actor_label('CloudPlatform_'+str(p.id));a.tags=[u.Name('L2CloudRollout'),u.Name('Memory'),u.Name('NoCollision')];a.set_folder_path('L2/Art/CloudPlatforms')
 a.set_actor_scale3d(u.Vector(p.size.x/500,p.size.y/500,1))
 c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_material(0,mat);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);a.set_actor_enable_collision(False)
 assert not a.get_actor_enable_collision()
 created.append(dict(id=str(p.id),size=vec(p.size),visual=a.get_actor_label()))
assert all(signature(a)==before[str(a.id)] for a in pieces),'Original gameplay or collision changed'
assert ls.save_current_level()
out=root/'SourceArt/L2/CloudSample'
report=dict(platform_count=len(platforms),platforms=created,all_gameplay_pieces_preserved=len(pieces),collision_and_gameplay_unchanged=True,conditional_platforms_unchanged=[str(a.id) for a in pieces if a.kind==u.L2CloudKind.PLATFORM and a not in platforms],backup=str(backup))
(out/'rollout-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
u.log('L2_CLOUD_ROLLOUT_OK '+json.dumps(report))
