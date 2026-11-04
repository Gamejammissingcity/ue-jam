"""Use a readable native-mesh paper seal on the approach-facing side of each potion."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());route=next(a for a in actors if isinstance(a,u.WML2CloudDirector)).get_editor_property('route')
ss=u.get_engine_subsystem(u.SubobjectDataSubsystem);dl=u.SubobjectDataBlueprintFunctionLibrary
cube=u.load_asset('/Engine/BasicShapes/Cube');sphere=u.load_asset('/Engine/BasicShapes/Sphere')
paper=u.load_asset('/Game/Art/L2/PotionTargets/M_OldPaperSeal');wax=u.load_asset('/Game/Art/L2/PotionTargets/M_LavenderWaxSeal');gold=u.load_asset('/Game/Art/L2/MechanismSamples/M_CreamGoldInlay')
assert cube and sphere and paper and wax and gold
report=[]
def add(p,mesh,name,pos,scale,yaw,mat):
 hs=ss.k2_gather_subobject_data_for_instance(p);h,reason=ss.add_new_subobject(u.AddNewSubobjectParams(parent_handle=hs[0],new_class=u.StaticMeshComponent,blueprint_context=None));c=dl.get_object(dl.get_data(h));assert isinstance(c,u.StaticMeshComponent),str(reason)
 ss.rename_subobject(h,u.Text(name));c.set_editor_property('component_tags',[u.Name('L2PotionLabelFinal')]);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_material(0,mat);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);c.set_world_location(pos,False,False);c.set_world_scale3d(u.Vector(*scale));c.set_world_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False,False);c.set_visibility(True,False)
for p in actors:
 if not isinstance(p,u.WML2CloudPiece) or p.kind!=u.L2CloudKind.TARGET or p.index!=0:continue
 cs=list(p.get_components_by_class(u.StaticMeshComponent));body=next(c for c in cs if c.component_has_tag('L2PotionTarget') and 'SM_Potion_' in c.static_mesh.get_name())
 for c in cs:
  if c.component_has_tag('L2PotionLabelFinal') or (c.component_has_tag('L2PotionTarget') and 'PaperSeal' in c.static_mesh.get_name()):c.destroy_component(c)
 step=next(s for s in route if str(s.get_editor_property('target'))==str(p.id) and s.get_editor_property('action')=='pulse');d=step.get_editor_property('position')-p.get_actor_location();yaw=math.degrees(math.atan2(d.y,d.x));t=math.radians(yaw);f=u.Vector(math.cos(t),math.sin(t),0)
 radius=body.static_mesh.get_bounds().box_extent.x*body.get_world_scale().x
 position=p.get_actor_location()+f*(radius+2)+u.Vector(0,0,-13)
 add(p,cube,'ReadablePaperSeal',position,(.018,min(34,radius*1.1)/100,.29),yaw,paper)
 add(p,sphere,'WaxFlowerSeal',position+f*1.9,(.035,.13,.13),yaw,wax)
 add(p,sphere,'WaxSealGoldCentre',position+f*3.6,(.008,.035,.035),yaw,gold)
 report.append(dict(id=str(p.id),radius=radius,paper_center=list(position.to_tuple()),label_yaw=yaw))
assert len(report)==7
assert ls.save_current_level();(root/'SourceArt/L2/PotionTargets/final-paper-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_POTION_LABEL_FINAL_OK')
