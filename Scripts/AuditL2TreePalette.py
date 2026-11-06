import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');lib=u.MaterialEditingLibrary;rows=[];mats={};graphs=[]
def info(m):
 p=m.get_path_name()
 if p in mats:return
 root=m
 while isinstance(root,u.MaterialInstance):root=root.parent
 d=dict(parent=root.get_path_name(),vectors={},scalars={})
 for n in lib.get_vector_parameter_names(m):
  v=lib.get_material_instance_vector_parameter_value(m,n);d['vectors'][str(n)]=[v.r,v.g,v.b,v.a]
 for n in lib.get_scalar_parameter_names(m):d['scalars'][str(n)]=lib.get_material_instance_scalar_parameter_value(m,n)
 mats[p]=d
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m or not any(s in m.get_name().lower() for s in ['tree','pine']):continue
  mm=[]
  for i,slot in enumerate(m.static_materials):
   mat=c.get_material(i)
   if mat:info(mat)
   mm.append(dict(index=i,slot=str(slot.material_slot_name),material=mat.get_path_name() if mat else ''))
  p=a.get_actor_location();rows.append(dict(actor=a.get_actor_label(),component=c.get_name(),mesh=m.get_path_name(),count=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1,position=list(p.to_tuple()),materials=mm,visible=c.is_visible()))
 for c in a.get_components_by_class(u.PCGComponent):
  try:g=c.get_graph()
  except Exception:continue
  if g and g.get_path_name() not in graphs:graphs.append(g.get_path_name())
for name in ['MI_Common_Forest','MI_Common_Pine','MI_Common_Olive','MI_Common_Cool','MI_Common_Gold','MI_Bark_Twisted']:
 m=u.load_asset('/Game/Art/L1/Materials/MixedForest/'+name)
 if m:info(m)
info(u.load_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree'))
(r/'Artifacts/L2-tree-palette-before.json').write_text(json.dumps(dict(trees=rows,materials=mats,graphs=graphs),indent=2));u.log('L2_TREE_PALETTE_AUDIT_OK')
