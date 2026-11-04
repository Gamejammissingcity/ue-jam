"""Face the imported paper label's actual offset toward the authored attack position."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());route=next(a for a in actors if isinstance(a,u.WML2CloudDirector)).get_editor_property('route');report=[]
for p in actors:
 if not isinstance(p,u.WML2CloudPiece) or p.kind!=u.L2CloudKind.TARGET or p.index!=0:continue
 cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionTarget') and 'PaperSeal' in c.static_mesh.get_name()];assert len(cs)==1,str(p.id)
 c=cs[0];b=c.static_mesh.get_bounds();step=next(s for s in route if str(s.get_editor_property('target'))==str(p.id) and s.get_editor_property('action')=='pulse');d=step.get_editor_property('position')-p.get_actor_location()
 yaw=math.degrees(math.atan2(d.y,d.x))-math.degrees(math.atan2(b.origin.y,b.origin.x))
 c.set_world_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False,False)
 report.append(dict(id=str(p.id),imported_label_center=list(b.origin.to_tuple()),label_yaw=yaw))
assert ls.save_current_level();(root/'SourceArt/L2/PotionTargets/label-facing-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_POTION_LABEL_FACING_OK')
