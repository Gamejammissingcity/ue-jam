"""Orient each ceramic face toward its authored pulse position, without moving hit targets."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());director=next(a for a in actors if isinstance(a,u.WML2CloudDirector));route=director.get_editor_property('route');report=[]
for p in actors:
 if not isinstance(p,u.WML2CloudPiece) or p.kind!=u.L2CloudKind.TARGET:continue
 cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2MechanismRollout')];assert len(cs)==1
 c=cs[0];steps=[s for s in route if str(s.get_editor_property('target'))==str(p.id) and s.get_editor_property('action') in ('pulse','wrong_rune')];assert steps,str(p.id)
 delta=steps[0].get_editor_property('position')-p.get_actor_location();yaw=math.degrees(math.atan2(delta.y,delta.x))
 extent=c.static_mesh.get_bounds().box_extent;axis=min(range(3),key=lambda i:(extent.x,extent.y,extent.z)[i])
 pitch=90 if axis==2 else 0;yaw-=90 if axis==1 else 0
 old=c.get_world_rotation();c.set_world_rotation(u.Rotator(pitch=pitch,yaw=yaw,roll=0),False,False)
 rotation=c.get_world_rotation();report.append(dict(id=str(p.id),mesh_extent=list(extent.to_tuple()),before=[old.pitch,old.yaw,old.roll],after=[rotation.pitch,rotation.yaw,rotation.roll]))
assert ls.save_current_level();(root/'SourceArt/L2/MechanismRollout/orientation-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_MECHANISM_FACING_OK '+json.dumps(report))
