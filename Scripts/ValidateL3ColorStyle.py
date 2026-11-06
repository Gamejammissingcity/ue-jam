import unreal as u,json,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/ColorStyle';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary;assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');materials={};roots={};refs=[]
def color(v):return [v.r,v.g,v.b,v.a]
def info(m):
 path=m.get_path_name()
 if path in materials:return
 root=m
 while isinstance(root,u.MaterialInstance):root=root.get_editor_property('parent')
 rp=root.get_path_name();exprs=lib.get_material_expressions(root);params={}
 for e in exprs:
  if isinstance(e,u.MaterialExpressionScalarParameter):
   n=str(e.get_editor_property('parameter_name'));params[n]=lib.get_material_instance_scalar_parameter_value(m,n) if isinstance(m,u.MaterialInstance) else e.get_editor_property('default_value')
  elif isinstance(e,u.MaterialExpressionVectorParameter):
   n=str(e.get_editor_property('parameter_name'));params[n]=color(lib.get_material_instance_vector_parameter_value(m,n) if isinstance(m,u.MaterialInstance) else e.get_editor_property('default_value'))
 materials[path]=dict(root=rp,shading=str(root.get_editor_property('shading_model')),blend=str(root.get_editor_property('blend_mode')),parameters=params)
 if rp not in roots:roots[rp]=dict(shading=materials[path]['shading'],expressions=[dict(type=e.get_class().get_name(),code=e.get_editor_property('code') if isinstance(e,u.MaterialExpressionCustom) else None) for e in exprs])
for a in sc.get_all_level_actors():
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh or not c.is_visible():continue
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if not m:continue
   info(m);refs.append(dict(actor=a.get_name(),label=a.get_actor_label(),component=c.get_name(),mesh=c.static_mesh.get_path_name(),material=m.get_path_name(),slot=i,instances=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1))
for p in ['/Game/Art/L2/BuildingStyle/M_L1PaintedStructure','/Game/Art/L1/Materials/NatureCel/M_L1_NatureCel']:info(u.load_asset(p))
(O/'inventory-after.json').write_text(json.dumps(dict(materials=materials,roots=roots,references=refs,map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()),ensure_ascii=False,indent=2),encoding='utf8');u.log('L3_COLOR_STYLE_AUDIT_OK '+str(len(materials)))

changes=json.loads((O/'apply-report.json').read_text('utf8'))['changed'];lookup={(x['actor'],x['component'],x['slot']):x['material'] for x in refs}
assert all(lookup.get((x['actor'],x['component'],x['slot']),x['after'])==x['after'] for x in changes)
assert all('MSM_UNLIT' in materials[x['after']]['shading'] for x in changes if 'GrassStoneTransition' not in x['after'])
old=['/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Grass','/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Leaves'];rules=[]
for w in [0,1]:
 g=u.load_asset('/Game/Art/L3/Environment/PCG_L3_L2Environment_'+str(w))
 for node in g.nodes:
  settings=node.get_settings()
  if not isinstance(settings,u.PCGStaticMeshSpawnerSettings):continue
  for entry in settings.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries'):
   d=entry.get_editor_property('descriptor')
   for m in d.get_editor_property('override_materials'):
    if m:assert not any(m.get_path_name().startswith(p+'.') for p in old)
    if m and '/ColorStyle/' in m.get_path_name():rules.append(m.get_path_name())
assert len(rules)>=4
(O/'validation.json').write_text(json.dumps(dict(saved_materials_verified=len(changes),pcg_muted_rules=len(rules),passed=True),indent=2))
u.log('L3_COLOR_STYLE_READBACK_OK')
