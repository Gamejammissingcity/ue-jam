import unreal as u,json,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/PharmacySurfaceReplacement';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
panel=u.load_asset('/Game/Art/L2/Detail/Meshes/SM_PharmacyClosedPanel');hidden=u.load_asset('/Game/Art/L2/Detail/Pharmacy/M_Pharmacy_CollisionOnly');assert panel and hidden
v=next(a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGPharmacyEnvelope'))
# Snapshot the already-generated original boxes before changing display materials.
records=[]
for c in v.get_components_by_class(u.InstancedStaticMeshComponent):
 if not c.static_mesh or c.static_mesh.get_path_name()!='/Engine/BasicShapes/Cube.Cube':continue
 mats=[c.get_material(i) for i in range(c.get_num_materials())];names=[m.get_name() for m in mats if m]
 if not any(x in names for x in ['MI_Ivory_Plaster','MI_Ivory_Windows','MI_Ivory_Wood_Light']):continue
 for i in range(c.get_instance_count()):records.append((c.get_instance_transform(i,world_space=True),mats,names))
assert records,'No structural surface instances found'
for a in list(sub.get_all_level_actors()):
 if a.actor_has_tag('L2PharmacyReplacementSurface'):sub.destroy_actor(a)
for i,(t,mats,names) in enumerate(records):
 a=sub.spawn_actor_from_class(u.StaticMeshActor,t.translation,t.rotation.rotator());a.set_actor_label('L2PharmacySurface_%03d'%i);a.tags=[u.Name('L2PharmacyReplacementSurface'),u.Name('Reality')];a.set_folder_path('L2/Art/PharmacySurfaces');c=a.static_mesh_component;c.set_static_mesh(panel);a.set_actor_transform(t,False,False)
 for j,m in enumerate(mats):c.set_material(j,m)
 c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
# Keep original collision boxes at exactly the same transforms, rendering them invisible.
g=u.load_asset('/Game/Art/L2/Detail/Pharmacy/PCG_L2_PharmacyEnvelope');changed=0
for n in g.nodes:
 st=n.get_settings()
 if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
 sel=st.get_editor_property('mesh_selector_parameters');es=list(sel.get_editor_property('mesh_entries'))
 for e in es:
  d=e.get_editor_property('descriptor');m=d.get_editor_property('static_mesh');mats=d.get_editor_property('override_materials');names=[x.get_name() for x in mats if x]
  if m and m.get_path_name()=='/Engine/BasicShapes/Cube.Cube' and any(x in names for x in ['MI_Ivory_Plaster','MI_Ivory_Windows','MI_Ivory_Wood_Light']):d.set_editor_property('override_materials',[hidden]);e.set_editor_property('descriptor',d);changed+=1
 sel.set_editor_property('mesh_entries',es)
assert changed==3,changed
assert u.EditorAssetLibrary.save_loaded_asset(g)
for c in v.get_components_by_class(u.InstancedStaticMeshComponent):
 mats=[c.get_material(i) for i in range(c.get_num_materials())]
 if c.static_mesh and c.static_mesh.get_path_name()=='/Engine/BasicShapes/Cube.Cube' and any(m and m.get_name() in ['MI_Ivory_Plaster','MI_Ivory_Windows','MI_Ivory_Wood_Light'] for m in mats):
  for j in range(c.get_num_materials()):c.set_material(j,hidden)
assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(surfaces=len(records),hidden_collision_branches=changed,original_collision_preserved=True),indent=2));u.log('PHARMACY_SURFACES_REPLACED_OK')
