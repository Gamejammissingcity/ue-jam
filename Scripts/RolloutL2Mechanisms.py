"""Replace remaining target/recharge spheres and give the three runes distinct inlays."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/MechanismRollout';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)]
selected=[p for p in pieces if p.kind in (u.L2CloudKind.TARGET,u.L2CloudKind.RECHARGE)]
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-mechanism-rollout.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 c=a.mesh;r=a.get_actor_rotation()
 return [list(a.get_actor_location().to_tuple()),list(a.get_actor_scale3d().to_tuple()),[r.pitch,r.yaw,r.roll],list(a.size.to_tuple()),c.static_mesh.get_path_name(),str(c.get_collision_profile_name()),str(c.get_collision_enabled()),str(a.kind),str(a.requires_flag),str(a.sets_flag),a.duration,a.delay,list(a.motion.to_tuple()),a.period,a.boost,a.index,a.world_filter]
before={str(p.id):sig(p) for p in pieces}
helper=(root/'Scripts/BuildL2MechanismSamples.py').read_text(encoding='utf-8-sig');helper=helper[helper.index('lib=u.MaterialEditingLibrary'):helper.index('# Small ceramic')];exec(compile(helper,'MechanismHelpers','exec'))
flower=u.load_asset('/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicFlowerCharm');lamp=u.load_asset('/Game/Art/L2/MechanismSamples/Meshes/SM_FrostedMintLantern');assert flower and lamp
runes={1:flower}
for index,name in [(2,'Moon'),(3,'Water')]:
 verts=[];faces=[];ellipsoid((0,0,0),(13,47,55),'Copper');ellipsoid((0,0,0),(15,43,51),'Ceramic')
 for side in (-1,1):
  if index==2:
   for j in range(35):
    t=math.pi*(.25+1.5*j/34);ellipsoid((side*16,22*math.cos(t),22*math.sin(t)),(2.4,4.4,4.4),'Petal',12,6)
  else:
   for row in (-1,0,1):
    for j in range(18):
     y=-25+j*50/17;z=row*15+3*math.sin(j*.5);ellipsoid((side*16,y,z),(2.2,2.7,2.7),'Petal',12,6)
 torus((0,0,64),10,3,'Copper','x');ellipsoid((0,0,-60),(5,8,10),'Petal',16,8)
 runes[index]=export('SM_Ceramic'+name+'Rune')
ss=u.get_engine_subsystem(u.SubobjectDataSubsystem);dl=u.SubobjectDataBlueprintFunctionLibrary
for a in actors:
 if a.actor_has_tag('L2MechanismSample'):sub.destroy_actor(a)
for p in selected:
 for c in p.get_components_by_class(u.StaticMeshComponent):
  if c.component_has_tag('L2MechanismRollout'):c.destroy_component()
checkpoints=[p for p in pieces if p.kind==u.L2CloudKind.CHECKPOINT];items=[]
route=next(a for a in actors if isinstance(a,u.WML2CloudDirector)).get_editor_property('route')
for p in selected:
 recharge=p.kind==u.L2CloudKind.RECHARGE
 mesh=lamp if recharge else runes.get(p.index,flower)
 handles=ss.k2_gather_subobject_data_for_instance(p)
 handle,reason=ss.add_new_subobject(u.AddNewSubobjectParams(parent_handle=handles[0],new_class=u.StaticMeshComponent,blueprint_context=None))
 c=dl.get_object(dl.get_data(handle));assert isinstance(c,u.StaticMeshComponent),str(reason)
 ss.rename_subobject(handle,u.Text('FrostedLantern' if recharge else 'CeramicRune' if p.index else 'CeramicCharm'))
 c.set_editor_property('component_tags',[u.Name('L2MechanismRollout')]);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
 c.set_world_location(p.get_actor_location(),False,False);c.set_world_scale3d(u.Vector(1,1,1))
 yaw=0
 if not recharge:
  steps=[s for s in route if str(s.get_editor_property('target'))==str(p.id) and s.get_editor_property('action') in ('pulse','wrong_rune')];assert steps,str(p.id)
  d=steps[0].get_editor_property('position')-p.get_actor_location();yaw=math.degrees(math.atan2(d.y,d.x))
 c.set_world_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False,False);c.set_visibility(True,False)
 for i,slot in enumerate(mesh.static_materials):c.set_material(i,mats[str(slot.material_slot_name)])
 p.mesh.set_visibility(False,False);items.append(dict(id=str(p.id),kind='lantern' if recharge else 'rune' if p.index else 'charm',rune_index=p.index))
assert all(sig(p)==before[str(p.id)] for p in pieces),'Gameplay or collision changed'
assert ls.save_current_level()
assert ls.load_level('/Engine/Maps/Entry');assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for p in [a for a in sub.get_all_level_actors() if isinstance(a,u.WML2CloudPiece)]:
 assert sig(p)==before[str(p.id)]
 if p.kind in (u.L2CloudKind.TARGET,u.L2CloudKind.RECHARGE):
  cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2MechanismRollout')]
  assert len(cs)==1 and str(cs[0].get_collision_profile_name())=='NoCollision',str(p.id)
report=dict(items=items,counts={k:sum(x['kind']==k for x in items) for k in ('charm','rune','lantern')},preserved_pieces=len(pieces),original_collision_and_motion_unchanged=True,components_reload_verified=True,rune_order_unchanged=[2,1,3,2,1,3],backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_MECHANISM_ROLLOUT_OK '+json.dumps(report))
