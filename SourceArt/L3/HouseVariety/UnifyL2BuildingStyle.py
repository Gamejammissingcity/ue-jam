"""Apply the latest L1 painted architecture to L2, including persistent PCG descriptors."""
import unreal as u,json,hashlib,re,time
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/BuildingStyle';out.mkdir(parents=True,exist_ok=True)
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
mapfile=r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap';backup=r/'Artifacts/L2_before_L1_building_style.umap'
if not backup.exists():backup.write_bytes(mapfile.read_bytes())
l1files=list((r/'Content/Art/L1/Materials/StructureRepair').glob('*.uasset'));l1hash={str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest() for p in l1files}
def vec(v):return [round(v.x,4),round(v.y,4),round(v.z,4)]
def signature(a):
 q=a.get_actor_rotation();rows=[]
 for c in a.get_components_by_class(u.StaticMeshComponent):
  rows.append([c.get_name(),c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled()),c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1])
 return [vec(a.get_actor_location()),[round(q.pitch,4),round(q.yaw,4),round(q.roll,4)],vec(a.get_actor_scale3d()),a.get_actor_enable_collision(),rows]
actors=list(sub.get_all_level_actors());protected={a.get_name():signature(a) for a in actors}
base='/Game/Art/L2/BuildingStyle';source='/Game/Art/L1/Materials/StructureRepair'
def duplicate(src,dst):
 return ae.load_asset(dst) if ae.does_asset_exist(dst) else ae.duplicate_asset(src,dst)
master=duplicate(source+'/M_PaintedStructure',base+'/M_L1PaintedStructure');assert master
lib.set_material_usage(master,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);lib.recompile_material(master);ae.save_loaded_asset(master,only_if_is_dirty=False)
palette={}
for key in ['Wood','Wood_Light','Plaster','RoofTiles_Red','Stone_Dark','Stone_Light','Windows']:
 mi=duplicate(source+'/MI_Inn_'+key,base+'/MI_L2_'+key);lib.set_material_instance_parent(mi,master);lib.update_material_instance(mi);ae.save_loaded_asset(mi,only_if_is_dirty=False);palette[key]=mi
mapping={};changes=[];meshes=set();graphs=[]
def replacement(m):
 if not m:return None
 name=m.get_name()
 if name.startswith('MI_L2_') and m.get_path_name().startswith(base):return m
 n=name.lower().replace('m_haze_','')
 key=None
 if 'collisiononly' in n:return None
 if any(t in n for t in ['roundtiles','roof','rooftiles']):key='RoofTiles_Red'
 elif any(t in n for t in ['windowglass','insetwindow']):key='Windows'
 elif 'plaster' in n:key='Plaster'
 elif any(t in n for t in ['darkwood','darktimber']):key='Wood'
 elif any(t in n for t in ['woodtrim','warmwood']):key='Wood_Light'
 elif any(t in n for t in ['unevenbrick','terracestone','_brick']):key='Stone_Light'
 elif any(t in n for t in ['stonemass','wellstone']):key='Stone_Dark'
 if key:mapping[m.get_path_name()]=palette[key].get_path_name();return palette[key]
 return None
def architecture(a,c):
 label=a.get_actor_label();path=c.static_mesh.get_path_name() if c.static_mesh else ''
 if '/PCGBuildings/Meshes/SM_SM_L2_Building' in path or '/Detail/Meshes/SM_Gable' in path or 'SM_PharmacyGableCaps' in path:return True
 if label.startswith('L2Town_House'):return True
 if label.startswith('PCG_L2_') and any(s in label for s in ['PharmacyEnvelope','StairAndFacadeDetail']):return True
 if label.startswith('L2Art_') and any(s in label for s in ['Wall','Upper','Roof','PharmacyFloor','Stairs','WellMasonry']):return True
 if label.startswith('L2Detail_') and any(s in label for s in ['Pharmacy','NearWindow','NearShutters','HerbalSign','WindowBox']):return True
 if label.startswith('L2P23_') and any(s in label for s in ['StoneTerrace','TerraceCap','Doorstep']):return True
 return False
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or not architecture(a,c):continue
  if '/PCGBuildings/Meshes/SM_SM_L2_Building' in c.static_mesh.get_path_name() or '/Detail/Meshes/SM_Gable' in c.static_mesh.get_path_name():meshes.add(c.static_mesh)
  for i in range(c.get_num_materials()):
   old=c.get_material(i);new=replacement(old)
   if new and new!=old:c.set_material(i,new);changes.append([a.get_actor_label(),c.get_name(),i,old.get_path_name(),new.get_path_name()])
# Mesh defaults cover future instances; PCG overrides must also be updated for regeneration.
for mesh in meshes:
 for i in range(len(mesh.static_materials)):
  new=replacement(mesh.get_material(i))
  if new:mesh.set_material(i,new)
 ae.save_loaded_asset(mesh,only_if_is_dirty=False)
for a in actors:
 pc=a.get_component_by_class(u.PCGComponent)
 if not pc:continue
 g=pc.get_graph();changed=False
 for node in g.nodes:
  st=node.get_settings()
  if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
  selector=st.get_editor_property('mesh_selector_parameters')
  if not isinstance(selector,u.PCGMeshSelectorWeighted):continue
  entries=list(selector.get_editor_property('mesh_entries'));dirty=False
  for entry in entries:
   desc=entry.get_editor_property('descriptor');mesh=desc.get_editor_property('static_mesh')
   if not mesh:continue
   # Match only components already classified as architecture in this graph's actor.
   if not any(c.static_mesh==mesh and architecture(a,c) for c in a.get_components_by_class(u.StaticMeshComponent)):continue
   mats=list(desc.get_editor_property('override_materials'))
   if not mats:mats=[mesh.get_material(i) for i in range(len(mesh.static_materials))]
   result=[replacement(m) or m for m in mats]
   if result!=mats or not desc.get_editor_property('override_materials'):
    desc.set_editor_property('override_materials',result);entry.set_editor_property('descriptor',desc);dirty=True
  if dirty:selector.set_editor_property('mesh_entries',entries);changed=True
 if changed:ae.save_loaded_asset(g,only_if_is_dirty=False);graphs.append(g.get_path_name())
assert {a.get_name():signature(a) for a in sub.get_all_level_actors()}==protected
assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==h for p,h in l1hash.items())
assert changes,'No architecture materials changed'
assert ls.save_current_level()
report=dict(master_source=source+'/M_PaintedStructure',bands=[.62,.82,1.0],thresholds=[.38,.72],material_slots_changed=len(changes),actors_changed=len(set(c[0] for c in changes)),template_meshes=len(meshes),pcg_graphs=graphs,mapping=mapping,changes=changes,protected=protected,l1_hashes=l1hash,all_transforms_and_collision_preserved=True)
(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_BUILDING_STYLE_OK '+str(len(changes)))
u.SystemLibrary.quit_editor()
