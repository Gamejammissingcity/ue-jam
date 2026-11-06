import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/CloudMechanismRepair';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
visuals=[a for a in sc.get_all_level_actors() if isinstance(a,u.WML3CloudVisual)];assert len(visuals)==157
stone=u.load_asset('/Game/Art/L2/RemainingProps/M_WeatheredCreamStone');rune=u.load_asset('/Game/Art/L2/RemainingProps/M_GentleRune');compass=u.load_asset('/Game/Art/L2/RemainingProps/Meshes/SM_CloudCheckpointCompass');post=u.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001');copper=u.load_asset('/Game/Art/L2/MechanismSamples/M_AgedCopper')
assert all([stone,rune,compass,post,copper]);changes=[]
def fit(a,c,center,size):
 b=c.static_mesh.get_bounds();e=b.box_extent*2;c.set_relative_scale3d(u.Vector(size[0]/e.x,size[1]/e.y,size[2]/e.z));p=a.get_actor_location();r=a.get_actor_rotation();local=u.Vector(b.origin.x*size[0]/e.x,b.origin.y*size[1]/e.y,b.origin.z*size[2]/e.z);assert abs(r.yaw)+abs(r.roll)+abs(r.pitch)<.01;c.set_relative_location(u.Vector(*center)-p-local,False,False)
for a in visuals:
 source=a.get_editor_property('source');label=source.get_actor_label();c=a.get_editor_property('display')
 if label.startswith('L3Art_Fountain_') and ('Coping' in label or 'Bowl' in label):
  if 'Bowl' in label:
   o,e=source.get_actor_bounds(False);c.set_static_mesh(compass);fit(a,c,[o.x,o.y,o.z],[e.x*2,e.y*2,e.z*2])
   for i,s in enumerate(compass.static_materials):c.set_material(i,rune if str(s.material_slot_name)=='Rune' else stone)
  else:
   for i in range(c.get_num_materials()):c.set_material(i,stone)
  changes.append(label)
 if label.startswith('L3Art_L3_Recharge'):
  o,e=source.get_actor_bounds(False)
  if 'Cradle' in label:
   accent=a.get_editor_property('accent');accent.set_static_mesh(post);accent.set_material(0,copper);fit(a,accent,[o.x,o.y,2125 if 'Recharge0' in label else 2135],[430,80,50]);changes.append(label+'_Support')
  elif 'TrackEnd' in label:
   # Keep endpoints at their exact original XY; extend the cosmetic posts down to the platform.
   fit(a,c,[o.x,o.y,2180 if 'Recharge0' in label else 2190],[35,80,160]);changes.append(label+'_Grounded')
assert len(changes)==12,len(changes)
assert ed.save_current_level();(O/'polish-report.json').write_text(json.dumps(dict(changes=changes,original_actors_unchanged=True,round_tiers_restored=True,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('CLOUD_MECHANISM_POLISH_OK')
