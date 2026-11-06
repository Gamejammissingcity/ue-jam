import unreal as u
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
g=u.load_asset('/Game/Art/L2/Detail/Pharmacy/PCG_L2_PharmacyEnvelope')
for n in g.nodes:
 s=n.get_settings()
 if not isinstance(s,u.PCGStaticMeshSpawnerSettings):continue
 sel=s.get_editor_property('mesh_selector_parameters');es=list(sel.get_editor_property('mesh_entries'))
 for e in es:
  d=e.get_editor_property('descriptor');m=d.get_editor_property('static_mesh')
  if m and 'SM_PharmacyClosedPanel' in m.get_name():d.set_editor_property('static_mesh',u.load_asset('/Engine/BasicShapes/Cube'));e.set_editor_property('descriptor',d)
 sel.set_editor_property('mesh_entries',es)
assert u.EditorAssetLibrary.save_loaded_asset(g)
for a in sub.get_all_level_actors():
 if a.actor_has_tag('L2PCGPharmacyEnvelope'):
  pc=a.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);pc.generate_local(True)
assert ls.save_current_level();u.log('STRUCTURE_RESTORED_OK')
