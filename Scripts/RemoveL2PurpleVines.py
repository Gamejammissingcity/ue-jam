"""Remove the purple vine decoration while preserving the original barrier actors."""
import unreal as u
from pathlib import Path
import json
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)]
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-vine-removal.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(p):
 c=p.mesh;r=p.get_actor_rotation()
 return [list(p.get_actor_location().to_tuple()),list(p.get_actor_scale3d().to_tuple()),[r.pitch,r.yaw,r.roll],list(p.size.to_tuple()),c.static_mesh.get_path_name(),str(c.get_collision_profile_name()),str(c.get_collision_enabled()),str(p.kind),str(p.requires_flag),str(p.sets_flag),p.index,p.duration,p.delay,list(p.motion.to_tuple()),p.period,p.boost,p.world_filter]
before={str(p.id):sig(p) for p in pieces};removed=[]
for a in actors:
 for c in list(a.get_components_by_class(u.StaticMeshComponent)):
  if c.static_mesh and c.static_mesh.get_name()=='SM_VineCopperRestraint':
   removed.append(a.get_actor_label());c.destroy_component(c)
assert len(removed)==6,removed
assert all(sig(p)==before[str(p.id)] for p in pieces),'Gameplay or collision changed'
assert ls.save_current_level();assert ls.load_level('/Engine/Maps/Entry');assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for a in sub.get_all_level_actors():
 if isinstance(a,u.WML2CloudPiece):assert sig(a)==before[str(a.id)]
 for c in a.get_components_by_class(u.StaticMeshComponent):assert not(c.static_mesh and c.static_mesh.get_name()=='SM_VineCopperRestraint')
report=dict(removed=removed,removed_count=len(removed),original_gameplay_and_collision_unchanged=True,reload_verified=True,backup=str(backup))
(root/'SourceArt/L2/RemainingProps/vine-removal-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_VINES_REMOVED_OK '+json.dumps(report))
