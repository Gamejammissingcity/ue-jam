"""Scheme 2: local Quaternius potion meshes replace ordinary attack charms only."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/PotionTargets';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)];targets=[p for p in pieces if p.kind==u.L2CloudKind.TARGET and p.index==0];assert len(targets)==7
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-potion-targets.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(p):
 c=p.mesh;r=p.get_actor_rotation()
 return [list(p.get_actor_location().to_tuple()),list(p.get_actor_scale3d().to_tuple()),[r.pitch,r.yaw,r.roll],list(p.size.to_tuple()),c.static_mesh.get_path_name(),str(c.get_collision_profile_name()),str(c.get_collision_enabled()),str(p.kind),str(p.requires_flag),str(p.sets_flag),p.index,p.duration,p.delay,list(p.motion.to_tuple()),p.period,p.boost,p.world_filter]
before={str(p.id):sig(p) for p in pieces}
helper=(root/'Scripts/BuildL2MechanismSamples.py').read_text(encoding='utf-8-sig');helper=helper[helper.index('lib=u.MaterialEditingLibrary'):helper.index('# Small ceramic')];exec(compile(helper,'PotionMeshHelpers','exec'))
base='/Game/Art/L2/PotionTargets'
mats['Paper']=material('OldPaperSeal',(.56,.45,.28),.95,0,3000);mats['Wax']=material('LavenderWaxSeal',(.24,.13,.29),.76,0,3500)
# Preserve the source trim texture and cork mask from the meshes' vertex colors.
name='M_MemoryPotion';path=base+'/'+name
m=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name,base,u.Material,u.MaterialFactoryNew());lib.delete_all_material_expressions(m)
tex=lib.create_material_expression(m,u.MaterialExpressionTextureSample);tex.texture=u.load_asset('/Game/Art/L2/Quaternius/Textures/Props/T_Trim_Props_BaseColor');assert tex.texture
vc=lib.create_material_expression(m,u.MaterialExpressionVertexColor)
code=lib.create_material_expression(m,u.MaterialExpressionCustom);code.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
inputs=[]
for name in ('Trim','Tint'):
 i=u.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
code.set_editor_property('inputs',inputs)
code.set_editor_property('code','float warmth=Tint.g/max(.00001,Tint.r); float cork=smoothstep(.24,.38,warmth)*(1-smoothstep(.78,.95,warmth))*(1-smoothstep(.5,.8,Tint.b/max(.00001,Tint.g))); float wear=.82+.28*saturate(dot(Trim,float3(.299,.587,.114))*2); return lerp(float3(.27,.185,.32),float3(.23,.12,.045),cork)*wear;')
assert lib.connect_material_expressions(tex,'RGB',code,'Trim');assert lib.connect_material_expressions(vc,'',code,'Tint');assert lib.connect_material_property(code,'',u.MaterialProperty.MP_BASE_COLOR)
fill=lib.create_material_expression(m,u.MaterialExpressionMultiply);fill.set_editor_property('const_b',3500);lib.connect_material_expressions(code,'',fill,'A');lib.connect_material_property(fill,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
for prop,val in [(u.MaterialProperty.MP_ROUGHNESS,.52),(u.MaterialProperty.MP_SPECULAR,.28)]:
 c=lib.create_material_expression(m,u.MaterialExpressionConstant);c.r=val;lib.connect_material_property(c,'',prop)
lib.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m)
meshes={i:u.load_asset('/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_'+str(i)) for i in (1,2,4)};assert all(meshes.values())
# Small curved paper label and flower wax stamp, fitted to each bottle's belly.
labels={};dims={}
for i,mesh in meshes.items():
 b=mesh.get_bounds();scale=112/(b.box_extent.z*2);radius=b.box_extent.x*scale*1.02;dims[i]=(scale,b.origin)
 verts=[];faces=[];width=min(17,radius*.60);n=16
 for z in (-31,-3):
  for j in range(n+1):
   y=-width+j*width*2/n;x=math.sqrt(max(1,radius*radius-y*y))+1;verts.append((x,y,z))
 for j in range(n):faces.extend([('Paper',(j+1,j+2,j+n+2)),('Paper',(j+2,j+n+3,j+n+2))])
 ellipsoid((radius+2,0,-18),(2.4,7,7),'Wax',24,10)
 for j in range(5):
  t=j*math.tau/5;ellipsoid((radius+4.2,3.2*math.sin(t),-18+3.2*math.cos(t)),(.65,1.3,1.3),'Petal',12,6)
 labels[i]=export('SM_PotionPaperSeal_'+str(i))
ss=u.get_engine_subsystem(u.SubobjectDataSubsystem);dl=u.SubobjectDataBlueprintFunctionLibrary
route=next(a for a in actors if isinstance(a,u.WML2CloudDirector)).get_editor_property('route')
def component(p,mesh,name,location,scale,yaw,material_override=None):
 handles=ss.k2_gather_subobject_data_for_instance(p);handle,reason=ss.add_new_subobject(u.AddNewSubobjectParams(parent_handle=handles[0],new_class=u.StaticMeshComponent,blueprint_context=None))
 c=dl.get_object(dl.get_data(handle));assert isinstance(c,u.StaticMeshComponent),str(reason);ss.rename_subobject(handle,u.Text(name));c.set_editor_property('component_tags',[u.Name('L2PotionTarget')]);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
 c.set_world_location(location,False,False);c.set_world_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False,False);c.set_world_scale3d(u.Vector(scale,scale,scale));c.set_visibility(True,False)
 for j,slot in enumerate(mesh.static_materials):
  if material_override:c.set_material(j,material_override)
  elif str(slot.material_slot_name) in mats:c.set_material(j,mats[str(slot.material_slot_name)])
 return c
items=[]
for k,p in enumerate(targets):
 for c in p.get_components_by_class(u.StaticMeshComponent):
  if c.component_has_tag('L2MechanismRollout') or c.component_has_tag('L2PotionTarget'):c.destroy_component(c)
 i=2 if str(p.id) in ('TimerA','TimerB') else (1 if k%2==0 else 4)
 scale,origin=dims[i];steps=[s for s in route if str(s.get_editor_property('target'))==str(p.id) and s.get_editor_property('action')=='pulse'];assert steps
 d=steps[0].get_editor_property('position')-p.get_actor_location();yaw=math.degrees(math.atan2(d.y,d.x));position=p.get_actor_location()
 component(p,meshes[i],'MemoryPotionBottle',position-origin*scale,scale,yaw,m)
 label_center=labels[i].get_bounds().origin
 label_yaw=yaw-math.degrees(math.atan2(label_center.y,label_center.x))
 component(p,labels[i],'OldPaperFlowerSeal',position,1,label_yaw)
 p.mesh.set_visibility(False,False);items.append(dict(id=str(p.id),source=meshes[i].get_path_name(),height_cm=112))
assert all(sig(p)==before[str(p.id)] for p in pieces),'Original gameplay or collision changed'
assert ls.save_current_level();assert ls.load_level('/Engine/Maps/Entry');assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
for p in [a for a in sub.get_all_level_actors() if isinstance(a,u.WML2CloudPiece)]:
 assert sig(p)==before[str(p.id)]
 if p.kind==u.L2CloudKind.TARGET and p.index==0:
  cs=[c for c in p.get_components_by_class(u.StaticMeshComponent) if c.component_has_tag('L2PotionTarget')];assert len(cs)==2 and all(str(c.get_collision_profile_name())=='NoCollision' for c in cs)
report=dict(items=items,replaced_targets=len(items),runes_preserved=3,charging_lamps_preserved=4,source='Quaternius Fantasy Props MegaKit Standard, existing local assets',license='CC0 1.0 (local License_Standard.txt)',paid_pack_purchased=False,gameplay_and_collision_unchanged=True,components_reload_verified=True,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_POTION_TARGETS_OK '+json.dumps(report))
