"""Reuse L2 cloud assets and existing finished props; leave every original collider and interaction untouched."""
import unreal as u,json,ast,hashlib,shutil,re
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/CloudMechanismRepair';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(isinstance(a,u.WML3CloudVisual) for a in actors),'Already applied'
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False))
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeCloudMechanismRepair.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp}
by={a.get_actor_label():a for a in actors};inventory=json.loads((R/'SourceArt/L3/PrimitiveAudit20261106/inventory.json').read_text());assert inventory['map_sha256']==hashlib.sha256(mp.read_bytes()).hexdigest()
paths=dict(cloud='/Game/Art/L2/CloudSample/SM_CloudPlatformSample',lantern='/Game/Art/L2/MechanismSamples/Meshes/SM_FrostedMintLantern',compass='/Game/Art/L2/RemainingProps/Meshes/SM_CloudCheckpointCompass',rune='/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicWaterRune',moon='/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicMoonRune',stone='/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone',post='/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001',liner='/Game/Art/L3/Fountain/Meshes/SM_L3FountainBasinLiner')
meshes={k:load(v) for k,v in paths.items()};cream=load('/Game/Art/L2/CloudRendering/M_CreamCloud');timed=load('/Game/Art/L2/CloudRendering/M_CreamTimedCloud');stone=load('/Game/Art/L1/Materials/StructureRepair/MI_ChannelStone');wood=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber');copper=load('/Game/Art/L2/MechanismSamples/M_AgedCopper')
mats={slot:load('/Game/Art/L2/MechanismSamples/M_'+name) for slot,name in [('Ceramic','DustyLavenderCeramic'),('Copper','AgedCopper'),('Petal','CreamGoldInlay'),('Glass','FrostedMint'),('Light','WarmLampCore')]}
mats.update({slot:load('/Game/Art/L2/RemainingProps/M_'+name) for slot,name in [('Stone','WeatheredCreamStone'),('Rune','GentleRune')]})
made=[];hidden=[]
def create(source,key,center,size,material=None,rotation=None,cloud_scale=None):
 a=sc.spawn_actor_from_class(u.WML3CloudVisual,u.Vector(),rotation or u.Rotator());a.set_actor_label('L3CloudRepair_'+source.get_actor_label());a.set_folder_path('L3/Art/CloudMechanismRepair');a.tags=[u.Name('L3_CloudMechanismRepair'),u.Name('NoCollision')];a.set_actor_enable_collision(False);a.set_editor_property('source',source)
 c=a.get_editor_property('display');mesh=meshes[key];c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i,slot in enumerate(mesh.static_materials):
  m=material or mats.get(str(slot.material_slot_name)) or mesh.get_material(i);assert m and not any(t in m.get_path_name() for t in ['WorldGridMaterial','DefaultMaterial']),(key,str(slot.material_slot_name));c.set_material(i,m)
 b=mesh.get_bounds().box_extent*2
 if cloud_scale:scale=u.Vector(*cloud_scale)
 else:scale=u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z)
 c.set_relative_scale3d(scale);origin,extent=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+center[0]-origin.x,p.y+center[1]-origin.y,p.z+center[2]-origin.z),False,False)
 a.set_editor_property('offset',a.get_actor_location()-source.get_actor_location())
 for comp in source.get_components_by_class(u.StaticMeshComponent):comp.set_visibility(False,False);comp.set_cast_shadow(False)
 hidden.append(source.get_actor_label());made.append(dict(source=source.get_name(),label=source.get_actor_label(),visual=a.get_name(),mesh=mesh.get_path_name(),offset=xyz(a.get_editor_property('offset')),scale=xyz(scale),category=category));return a
cloudcats={'unfinished_cloud_entry_steps','unfinished_switchable_steps','unfinished_permanent_bridge','unfinished_cloud_stable_platform','unfinished_timed_platform'}
for row in inventory['visible_primitives']:
 category=row['category'];a=by[row['label']];center=row['bounds_center'];size=row['size'];label=row['label']
 if category in cloudcats:
  # L2 crown is exactly z=30 with a flat 500x500 walkable top; keep that top on the original collider.
  zscale=.35 if category in ['unfinished_cloud_entry_steps','unfinished_switchable_steps'] else .65
  mesh=meshes['cloud'];bounds=mesh.get_bounds();sx=size[0]/500;sy=size[1]/500
  # Bounds center is not the mesh pivot. Fit the crown, rather than the outer scalloped silhouette.
  desired=(center[0]+bounds.origin.x*sx,center[1]+bounds.origin.y*sy,center[2]+size[2]/2+(bounds.origin.z-30)*zscale)
  create(a,'cloud',desired,None,timed if category=='unfinished_timed_platform' else cream,cloud_scale=(sx,sy,zscale))
 elif category=='moving_recharge_sphere':create(a,'lantern',center,(180,180,200))
 elif category=='unfinished_recharge_mount':create(a,'compass' if 'Cradle' in label else 'post',center,size,None if 'Cradle' in label else copper)
 elif category=='unfinished_stair_bearing':create(a,'compass' if 'Bearing' in label else 'rune',center,size)
 elif category=='unfinished_lever':
  key='compass' if label.endswith('Pedestal') else 'rune' if label.endswith('Pivot') else 'post'
  rotation=a.get_actor_rotation() if label.endswith('Handle') else u.Rotator()
  if label.endswith('Grip'):rotation=u.Rotator(pitch=90)
  # Fit world bounds after rotation below for narrow handle and grip.
  new=create(a,key,center,size,wood if key=='post' else None,rotation)
  if key=='post':
   c=new.get_editor_property('display');o,e=new.get_actor_bounds(False);s=c.get_editor_property('relative_scale3d');c.set_relative_scale3d(u.Vector(s.x*size[0]/(2*e.x),s.y*size[1]/(2*e.y),s.z*size[2]/(2*e.z)))
   o,e=new.get_actor_bounds(False);p=new.get_actor_location();new.set_actor_location(p+u.Vector(*center)-o,False,False);new.set_editor_property('offset',new.get_actor_location()-a.get_actor_location())
 elif category=='unfinished_lever_pipe':create(a,'post',center,size,copper)
 elif category=='unfinished_fountain_body':create(a,'liner' if 'Bowl' in label else 'post' if 'Stem' in label else 'stone',center,size,copper if 'Stem' in label else stone)
 elif category=='unfinished_roof_route':create(a,'stone',center,size,stone)
 elif category=='unfinished_exit_marker':create(a,'post' if 'Obelisk' in label else 'moon',center,size,stone if 'Obelisk' in label else None)
assert sum(r['category'] in cloudcats for r in made)==127
assert sum(r['category']=='moving_recharge_sphere' for r in made)==2
assert len(made)==157,len(made)
assert all(norm(before[a.get_name()])==norm(fullsig(a)) for a in actors),'Original gameplay/collision/transform/material changed'
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
report=dict(created=made,hidden_originals=hidden,actor_count_before=len(actors),actor_count_after=len(sc.get_all_level_actors()),original_properties_preserved=True,other_maps_preserved=True,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest())
(O/'apply-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));u.log('L3_CLOUD_MECHANISM_REPAIR_OK '+str(len(made)))
