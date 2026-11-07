import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');lib=u.MaterialEditingLibrary;materials={};refs=[]
def info(m):
 p=m.get_path_name()
 if p in materials:return
 root=m
 while isinstance(root,u.MaterialInstance):root=root.get_editor_property('parent')
 d=dict(root=root.get_path_name(),shading=str(root.get_editor_property('shading_model')),blend=str(root.get_editor_property('blend_mode')),vectors={},scalars={},textures=[],constants=[])
 try:exprs=lib.get_material_expressions(root)
 except Exception:exprs=[]
 for e in exprs:
  try:
   if isinstance(e,u.MaterialExpressionVectorParameter):
    n=str(e.get_editor_property('parameter_name'));v=lib.get_material_instance_vector_parameter_value(m,n) if isinstance(m,u.MaterialInstance) else e.get_editor_property('default_value');d['vectors'][n]=[v.r,v.g,v.b,v.a]
   elif isinstance(e,u.MaterialExpressionScalarParameter):
    n=str(e.get_editor_property('parameter_name'));d['scalars'][n]=lib.get_material_instance_scalar_parameter_value(m,n) if isinstance(m,u.MaterialInstance) else e.get_editor_property('default_value')
   elif isinstance(e,u.MaterialExpressionTextureSample):
    t=e.get_editor_property('texture')
    if t:d['textures'].append(t.get_path_name())
   elif isinstance(e,u.MaterialExpressionConstant3Vector):
    v=e.get_editor_property('constant');d['constants'].append([v.r,v.g,v.b])
  except Exception:pass
 materials[p]=d
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or not c.get_editor_property('visible'):continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m or 'CollisionOnly' in m.get_name():continue
   info(m);refs.append(dict(label=a.get_actor_label(),mesh=c.static_mesh.get_path_name(),material=m.get_path_name(),slot=i))
d={'materials':materials,'references':refs,'lights':[],'postprocess':[]}
for a in sc.get_all_level_actors():
 if isinstance(a,(u.DirectionalLight,u.PointLight,u.RectLight,u.SkyLight)):
  c=a.get_component_by_class(u.LightComponentBase);x=dict(name=a.get_actor_label(),intensity=c.get_editor_property('intensity'))
  if isinstance(c,u.LightComponent):x.update(use_temperature=c.get_editor_property('use_temperature'),temperature=c.get_editor_property('temperature'))
  d['lights'].append(x)
 if isinstance(a,u.PostProcessVolume):d['postprocess'].append(dict(name=a.get_actor_label(),priority=a.priority,saturation=str(a.settings.color_saturation),exposure_bias=a.settings.auto_exposure_bias))
out=r/'Artifacts/L2ReplacementAcceptance/color-style-audit.json';out.write_text(json.dumps(d,indent=2));u.log('L2_COLOR_STYLE_AUDIT_OK')
