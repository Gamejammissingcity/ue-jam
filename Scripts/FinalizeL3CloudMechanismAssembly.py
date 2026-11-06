import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/CloudMechanismRepair';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
post=u.load_asset('/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001');plank=u.load_asset('/Game/Art/L2/Quaternius/Meshes/Village/SM_Floor_WoodDark');wood=u.load_asset('/Game/Art/L1/Materials/StructureRepair/MI_Timber');copper=u.load_asset('/Game/Art/L2/MechanismSamples/M_AgedCopper');changes=[]
def fit(c,mesh,local_size,mat):
 c.set_static_mesh(mesh);b=mesh.get_bounds();e=b.box_extent*2;s=u.Vector(local_size[0]/e.x,local_size[1]/e.y,local_size[2]/e.z);c.set_relative_scale3d(s);c.set_relative_location(u.Vector(-b.origin.x*s.x,-b.origin.y*s.y,-b.origin.z*s.z),False,False)
 for i in range(c.get_num_materials()):c.set_material(i,mat)
for a in sc.get_all_level_actors():
 if not isinstance(a,u.WML3CloudVisual):continue
 source=a.get_editor_property('source');label=source.get_actor_label();c=a.get_editor_property('display')
 if label=='L3Art_Lever_Handle':
  original=source.get_component_by_class(u.StaticMeshComponent);e=original.static_mesh.get_bounds().box_extent*2;s=source.get_actor_scale3d();fit(c,post,[e.x*s.x,e.y*s.y,e.z*s.z],wood);a.set_actor_location(source.get_actor_location(),False,False);a.set_actor_rotation(source.get_actor_rotation(),False);a.set_editor_property('offset',u.Vector());changes.append(label)
 elif label in ['L3Art_Lever_Grip','L3Art_Fountain_Pipe']:
  o,e=source.get_actor_bounds(False);a.set_actor_rotation(u.Rotator(),False);a.set_actor_location(o,False,False);a.set_editor_property('offset',o-source.get_actor_location());fit(c,plank,[e.x*2,e.y*2,e.z*2],wood if 'Grip' in label else copper);changes.append(label)
 elif label.startswith('L3Art_L3_Recharge') and label.endswith('Cradle'):
  accent=a.get_editor_property('accent');fit(accent,plank,[430,80,50],copper);p=source.get_actor_location();z=2125 if 'Recharge0' in label else 2135;offset=accent.get_editor_property('relative_location');accent.set_relative_location(offset+u.Vector(p.x,p.y,z)-a.get_actor_location(),False,False);changes.append(label+'_Support')
assert len(changes)==5;assert ed.save_current_level();(O/'assembly-final.json').write_text(json.dumps(dict(changes=changes,handle_matches_original_local_axes=True,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),indent=2));u.log('CLOUD_MECHANISM_ASSEMBLY_FINAL_OK')
