"""Finish the remaining cloud-prop table using cosmetic instance components."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/RemainingProps';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)]
def vec(v):return list(v.to_tuple())
def sig(a):
 c=a.mesh;r=a.get_actor_rotation()
 return [vec(a.get_actor_location()),vec(a.get_actor_scale3d()),[r.pitch,r.yaw,r.roll],vec(a.size),c.static_mesh.get_path_name(),str(c.get_collision_profile_name()),str(c.get_collision_enabled()),str(a.kind),str(a.requires_flag),str(a.sets_flag),a.duration,a.delay,vec(a.motion),a.period,a.boost,a.index,a.world_filter]
before={str(a.id):sig(a) for a in pieces}
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-remaining-props.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
helper=(root/'Scripts/BuildL2MechanismSamples.py').read_text(encoding='utf-8-sig')
helper=helper[helper.index('lib=u.MaterialEditingLibrary'):helper.index('# Small ceramic')].replace("base='/Game/Art/L2/MechanismSamples'","base='/Game/Art/L2/RemainingProps'")
exec(compile(helper,'MechanismMeshHelpers','exec'))
mats.update({'Vine':material('FadedVine',(.19,.105,.15),.94),'Leaf':material('SageLeaf',(.19,.32,.21),.88),'Stone':material('WeatheredCreamStone',(.43,.40,.32),.96),'Mist':material('BlueCloudMist',(.34,.48,.54),.94,0,5500),'Rune':material('GentleRune',(.19,.45,.37),.85,0,6500)})
mist=mats['Mist'];mist.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mist.set_editor_property('two_sided',True)
opacity=lib.get_material_property_input_node(mist,u.MaterialProperty.MP_OPACITY)
if not opacity:
 opacity=lib.create_material_expression(mist,u.MaterialExpressionConstant);opacity.r=.83;lib.connect_material_property(opacity,'',u.MaterialProperty.MP_OPACITY)
lib.recompile_material(mist);u.EditorAssetLibrary.save_loaded_asset(mist)
def reset():
 global verts,faces
 verts=[];faces=[]
def tube(points,radius,mat,n=8):
 start=len(verts)
 for j,p in enumerate(points):
  direction=u.Vector(*points[min(j+1,len(points)-1)])-u.Vector(*points[max(0,j-1)])
  direction=direction.normal();side=direction.cross(u.Vector(0,1,0))
  if side.length()<.01:side=direction.cross(u.Vector(1,0,0))
  side=side.normal();up=direction.cross(side).normal()
  for k in range(n):
   t=math.tau*k/n;q=u.Vector(*p)+(side*math.cos(t)+up*math.sin(t))*radius;verts.append(tuple(q.to_tuple()))
 for j in range(len(points)-1):
  for k in range(n):
   a=start+j*n+k+1;b=start+j*n+(k+1)%n+1;c=a+n;d=b+n;faces.extend([(mat,(a,b,c)),(mat,(b,d,c))])
def leaf(angle,mat='Leaf'):
 start=len(verts);ellipsoid((0,113,13),(49,108,17),mat,24,10)
 c=math.cos(angle);s=math.sin(angle)
 for i in range(start,len(verts)):
  x,y,z=verts[i];verts[i]=(x*c-y*s,x*s+y*c,z)
def stone(cx,cy,w,d,mat='Stone'):
 start=len(verts);bevel=min(w,d)*.06
 outline=[(-w/2+bevel,-d/2),(w/2-bevel,-d/2),(w/2,-d/2+bevel),(w/2,d/2-bevel),(w/2-bevel,d/2),(-w/2+bevel,d/2),(-w/2,d/2-bevel),(-w/2,-d/2+bevel)]
 for z,scale in [(-30,.97),(25,1),(30,.97)]:
  for x,y in outline:verts.append((cx+x*scale,cy+y*scale,z))
 for layer in range(2):
  for i in range(8):
   j=(i+1)%8;a=start+layer*8+i+1;b=start+layer*8+j+1;c=a+8;d=b+8;faces.extend([(mat,(a,b,c)),(mat,(b,d,c))])
 for i in range(1,7):faces.append((mat,(start+17,start+17+i,start+18+i)))
# 1. Vine restraints and a copper clasp, fitted to the original barrier envelope.
reset()
for phase in (0,math.pi):
 points=[(34*math.sin(t*.12+phase),1.9*math.cos(t*.15+phase),t) for t in range(-48,49,3)];tube(points,2.6,'Vine')
for z in (-32,30):tube([(-47+j*3,2*math.sin(j*.5),z+7*math.sin(j*.21)) for j in range(32)],2,'Vine')
ellipsoid((0,-3,0),(10,3.5,13),'Copper',24,12);ellipsoid((0,-6.4,3),(2,1,3),'Petal',16,8)
for x,z in [(-26,28),(24,-27),(-18,-24),(30,32)]:ellipsoid((x,-1,z),(7,1.5,3.5),'Leaf',16,8)
vines=export('SM_VineCopperRestraint')
# 2. Sage flower spring pad with low petals and a cream seed centre.
reset()
for i in range(8):leaf(i*math.tau/8)
ellipsoid((0,0,20),(59,59,12),'Petal',32,12);torus((0,0,23),77,4,'Copper');flower=export('SM_FlowerSpringPad')
# 3. An old copper compass badge embedded in a cloud checkpoint.
reset();ellipsoid((0,0,32),(90,90,4),'Copper',48,12);ellipsoid((0,0,36),(80,80,2),'Stone',48,10);torus((0,0,39),74,2,'Copper')
for i in range(4):
 t=i*math.pi/2;start=len(verts);verts.extend([(0,0,40),(52*math.cos(t),52*math.sin(t),40),(-10*math.sin(t),10*math.cos(t),40),(10*math.sin(t),-10*math.cos(t),40)]);faces.extend([('Petal',(start+1,start+2,start+3)),('Rune',(start+1,start+4,start+2))])
ellipsoid((0,0,42),(6,6,2),'Petal',16,8);compass=export('SM_CloudCheckpointCompass')
# 4. Timer cloud uses the approved silhouette, softened with pale translucent mist.
cloud=u.load_asset('/Game/Art/L2/CloudSample/SM_CloudPlatformSample');assert cloud
# 5. A weathered tiled rune bridge, with moon, flower and water inlays.
reset()
for row in range(5):
 for col in range(3):stone(-166+col*166,-198+row*99,163,96)
for x in (-130,0,130):torus((x,0,32),34,2,'Copper')
# Moon crescent uses a partial arc.
tube([(-130+22*math.cos(t),22*math.sin(t),35) for t in [math.pi*.25+j*math.pi*1.5/24 for j in range(25)]],4,'Rune')
for i in range(5):
 t=i*math.tau/5;ellipsoid((15*math.cos(t),15*math.sin(t),35),(8,8,2),'Rune',16,8)
for y in (-13,0,13):tube([(110+j*2,y+3*math.sin(j*.4),35) for j in range(21)],2,'Rune')
bridge=export('SM_WeatheredRuneBridge')
# Components belong to the original gameplay actor, so its hidden state also hides the art.
ss=u.get_engine_subsystem(u.SubobjectDataSubsystem);data_lib=u.SubobjectDataBlueprintFunctionLibrary
for p in pieces:
 for c in p.get_components_by_class(u.StaticMeshComponent):
  if c.component_has_tag('L2RemainingProp'):c.destroy_component()
changed=[]
def component(p,mesh,name,scale=(1,1,1),mat=None):
 handles=ss.k2_gather_subobject_data_for_instance(p)
 handle,reason=ss.add_new_subobject(u.AddNewSubobjectParams(parent_handle=handles[0],new_class=u.StaticMeshComponent,blueprint_context=None))
 c=data_lib.get_object(data_lib.get_data(handle));assert isinstance(c,u.StaticMeshComponent),str(reason)
 ss.rename_subobject(handle,u.Text(name));c.set_editor_property('component_tags',[u.Name('L2RemainingProp')]);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
 c.set_world_location(p.get_actor_location(),False,False);c.set_world_rotation(p.get_actor_rotation(),False,False);c.set_world_scale3d(u.Vector(*scale));c.set_visibility(True,False)
 for i,slot in enumerate(mesh.static_materials):
  key=str(slot.material_slot_name)
  if mat:c.set_material(i,mat)
  elif key in mats:c.set_material(i,mats[key])
 return c
for p in pieces:
 id=str(p.id);kind=p.kind;sc=(p.size.x/500,p.size.y/500,1)
 if kind==u.L2CloudKind.BARRIER:
  p.mesh.set_visibility(False,False);continue  # Purple vine decoration removed by user request.
 elif kind==u.L2CloudKind.SPRING:
  component(p,cloud,'SpringCloud',sc,mats['Leaf']);component(p,flower,'FlowerPad',sc);group='flower_springs'
 elif kind==u.L2CloudKind.CHECKPOINT:
  component(p,cloud,'CheckpointCloud',sc,mats['Glass']);component(p,compass,'CompassBadge',sc);group='compass_checkpoints'
 elif kind==u.L2CloudKind.TIMED:
  component(p,cloud,'TimedMistCloud',sc,mats['Mist']);group='timed_mist_clouds'
 elif id=='RuneBridge':
  component(p,bridge,'WeatheredRuneBridge',sc);group='rune_bridge'
 else:continue
 p.mesh.set_visibility(False,False);changed.append(dict(id=id,group=group))
ids={item['id'] for item in changed}
for a in actors:
 label=a.get_actor_label()
 if a.actor_has_tag('L2CloudArtTrim') and any(label.startswith('CloudTrim_'+id+'_') for id in ids):sub.destroy_actor(a)
assert all(sig(p)==before[str(p.id)] for p in pieces),'Original collision or gameplay changed'
assert ls.save_current_level()
# Reload from disk: require all instance components to survive serialization.
assert ls.load_level('/Engine/Maps/Entry');assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
reloaded=[p for p in sub.get_all_level_actors() if isinstance(p,u.WML2CloudPiece)]
for p in reloaded:
 assert sig(p)==before[str(p.id)],str(p.id)
 if str(p.id) in ids:
  cosmetics=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2RemainingProp')]
  assert cosmetics and all(c.get_collision_profile_name()=='NoCollision' for c in cosmetics),str(p.id)
report=dict(order=['vine_restraints','flower_springs','compass_checkpoints','timed_mist_clouds','rune_bridge'],items=changed,counts={g:sum(x['group']==g for x in changed) for g in set(x['group'] for x in changed)},preserved_gameplay_pieces=len(pieces),collision_unchanged=True,instance_components_reload_verified=True,visibility_follows_original_actor=True,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_REMAINING_PROPS_OK '+json.dumps(report))
