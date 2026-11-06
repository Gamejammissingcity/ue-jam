import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/L1TreePalette';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');rows=[];lib=u.MaterialEditingLibrary
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  m=c.static_mesh
  if not m or not m.get_name().startswith('SM_CommonTree_'):continue
  rows.append(dict(actor=a.get_name(),label=a.get_actor_label(),component=c.get_name(),mesh=m.get_path_name(),count=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1,slots=[dict(name=str(s.get_editor_property('imported_material_slot_name')),material=c.get_material(i).get_path_name() if c.get_material(i) else None) for i,s in enumerate(m.static_materials)]))
graphs=[]
for i in [0,1]:
 g=u.load_asset('/Game/Art/L3/Environment/PCG_L3_L2Environment_'+str(i));assert g;nodes=[]
 for n in g.nodes:
  settings=n.get_settings() if hasattr(n,'get_settings') else n.get_editor_property('settings')
  if isinstance(settings,u.PCGStaticMeshSpawnerSettings):
   selector=settings.get_editor_property('mesh_selector_parameters');entries=selector.get_editor_property('mesh_entries');nodes.append(dict(node=n.get_name(),settings=settings.get_name(),entries=[dict(mesh=str(e.get_editor_property('descriptor').get_editor_property('static_mesh')),materials=[str(m) for m in e.get_editor_property('descriptor').get_editor_property('override_materials')]) for e in entries]))
 graphs.append(dict(path=g.get_path_name(),nodes=nodes))
palette=[]
for name in ['Sage','CoolGreen','Olive']:
 m=u.load_asset('/Game/Art/L1/Materials/NatureCel/WarmPalette/MI_Tree_'+name);palette.append(dict(name=name,colors={p:[getattr(lib.get_material_instance_vector_parameter_value(m,p),ch) for ch in ['r','g','b','a']] for p in ['BrightColor','MiddleColor','DarkColor']},scalars={p:lib.get_material_instance_scalar_parameter_value(m,p) for p in ['ToneCount','CanopyNormalBlend','TextureColorStrength','PaintBreakup','DarkThreshold','LightThreshold']}))
(O/'inventory-before.json').write_text(json.dumps(dict(trees=rows,graphs=graphs,palette=palette),indent=2));u.log('L1_TREE_PALETTE_INSPECT_OK '+str(sum(r['count'] for r in rows)))
