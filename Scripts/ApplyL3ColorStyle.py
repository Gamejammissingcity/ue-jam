import unreal as u,json,ast,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/ColorStyle';lib=u.MaterialEditingLibrary;ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
actors=list(sc.get_all_level_actors())
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};snap=instances_snapshot(actors)
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeColorStyle.umap'
if not backup.exists():shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['Content/Art/L1','Content/Art/L2','Content/WaterMirrorTown/Levels'] for p in (R/folder).rglob('*') if p.is_file() and p!=mp}
base='/Game/Art/L3/ColorStyle/'
def dup(src,name):
 p=base+name
 return load(p) if ae.does_asset_exist(p) else ae.duplicate_asset(src,p)
def vectors(m,values):
 if isinstance(m,u.MaterialInstanceConstant):
  for k,v in values.items():lib.set_material_instance_vector_parameter_value(m,k,u.LinearColor(*v,1))
 else:
  for e in lib.get_material_expressions(m):
   if isinstance(e,u.MaterialExpressionVectorParameter) and str(e.get_editor_property('parameter_name')) in values:e.set_editor_property('default_value',u.LinearColor(*values[str(e.get_editor_property('parameter_name'))],1))
def save(m):
 if isinstance(m,u.Material):lib.recompile_material(m)
 else:lib.update_material_instance(m)
 assert ae.save_loaded_asset(m)
paint=dup('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure','M_L3PaintedStructure')
for e in lib.get_material_expressions(paint):
 if isinstance(e,u.MaterialExpressionCustom):
  code=[x.get_editor_property('code') for x in lib.get_material_expressions(load('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure')) if isinstance(x,u.MaterialExpressionCustom)][0];code=code.replace('T.rgb','lerp(dot(T.rgb,float3(.2126,.7152,.0722)).xxx,T.rgb,.72)');e.set_editor_property('code',code)
save(paint)
report=json.loads((R/'SourceArt/L3/DeliveredPack20261106/import-report.json').read_text('utf8'));u.log('TEXTURES '+str(report.get('textures')))
remap={}
for kind,tint in [('Fountain',(.88,.87,.78)),('SwitchBody',(.94,.88,.77)),('SwitchSigns',(.94,.91,.83))]:
 old=load('/Game/Art/L3/DeliveredPack20261106/Materials/M_Delivered'+kind)
 textures=[e.get_editor_property('texture') for e in lib.get_material_expressions(old) if isinstance(e,u.MaterialExpressionTextureSample) and e.get_editor_property('texture')]
 assert textures,kind
 p=base+'MI_'+kind
 mi=load(p) if ae.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset('MI_'+kind,base.rstrip('/'),u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(mi,paint);lib.set_material_instance_texture_parameter_value(mi,'BaseTexture',textures[0]);vectors(mi,{'Tint':tint});save(mi);remap[old.get_path_name()]=mi
well=dup('/Game/Art/L1/Materials/NatureCel/M_L1_NatureCel','M_L3WellPainted')
exprs=lib.get_material_expressions(well)
for e in exprs:
 if not isinstance(e,u.MaterialExpressionCustom):continue
 pos=lib.create_material_expression(well,u.MaterialExpressionWorldPosition);local=lib.create_material_expression(well,u.MaterialExpressionTransformPosition);local.set_editor_property('transform_source_type',u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD);local.set_editor_property('transform_type',u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL);assert lib.connect_material_expressions(pos,'',local,'')
 inputs=list(e.get_editor_property('inputs'));ci=u.CustomInput();ci.set_editor_property('input_name','LocalPos');inputs=[x for x in inputs if str(x.get_editor_property('input_name'))!='LocalPos'];inputs.append(ci);e.set_editor_property('inputs',inputs);lib.connect_material_expressions(local,'',e,'LocalPos')
 code=[x.get_editor_property('code') for x in lib.get_material_expressions(load('/Game/Art/L1/Materials/NatureCel/M_L1_NatureCel')) if isinstance(x,u.MaterialExpressionCustom)][0];code=code.replace('float3 color=ToneCount', 'float stone=(length(LocalPos.xy)<66 && LocalPos.z<90)?1:0;\nfloat3 Dark=lerp(Dark,float3(.16,.17,.145),stone);\nfloat3 Middle=lerp(Middle,float3(.32,.33,.28),stone);\nfloat3 Bright=lerp(Bright,float3(.51,.50,.42),stone);\nfloat3 color=ToneCount')
 # HLSL cannot redeclare input names: use distinct palette variables.
 code=code.replace('float3 Dark=','float3 WD=').replace('float3 Middle=','float3 WM=').replace('float3 Bright=','float3 WB=').replace('lerp(Dark,Bright,second)','lerp(WD,WB,second)').replace('lerp(lerp(Dark,Middle,first),Bright,second)','lerp(lerp(WD,WM,first),WB,second)');e.set_editor_property('code',code)
save(well)
wmi=dup('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree','MI_WellPainted');lib.set_material_instance_parent(wmi,well);vectors(wmi,{'BrightColor':(.40,.32,.22),'MiddleColor':(.25,.205,.145),'DarkColor':(.135,.12,.09)})
for k in ['TextureDetailStrength','TextureColorStrength']:lib.set_material_instance_scalar_parameter_value(wmi,k,0)
save(wmi)
ground={'GrassColor':(.145,.23,.105),'GrassMain':(.145,.23,.105),'GrassSun':(.225,.305,.145),'GrassDeep':(.07,.135,.055),'GrassDry':(.24,.225,.13)}
foliage={'MiddleColor':(.12,.20,.085),'BrightColor':(.19,.27,.115),'DarkColor':(.055,.105,.05),'GrassMain':(.12,.20,.085),'GrassSun':(.19,.27,.115),'GrassDeep':(.055,.105,.05),'GrassDry':(.23,.215,.13)}
for src,name,values in [('/Game/Art/L3/GroundTransition/M_GrassStoneTransition','M_GrassStoneTransitionMuted',ground),('/Game/Art/L2/VegetationPilot/Materials/MI_PilotMeadow','MI_MeadowMuted',ground),('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Grass','MI_VergeGrassMuted',foliage),('/Game/Art/L2/PCGBuildings/RoadVerges/MI_Verge_Leaves','MI_VergeLeavesMuted',foliage)]:
 m=dup(src,name);vectors(m,values);save(m);remap[load(src).get_path_name()]=m
changed=[]
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if not c.static_mesh:continue
  for i in range(c.get_num_materials()):
   old=c.get_material(i)
   if not old:continue
   new=wmi if a.get_actor_label().startswith('L3Delivered_Well_') else remap.get(old.get_path_name())
   if new and new!=old:c.set_material(i,new);changed.append(dict(actor=a.get_name(),label=a.get_actor_label(),component=c.get_name(),slot=i,before=old.get_path_name(),after=new.get_path_name()))
rules=[]
for world in [0,1]:
 g=load('/Game/Art/L3/Environment/PCG_L3_L2Environment_'+str(world))
 for node in g.nodes:
  settings=node.get_settings()
  if not isinstance(settings,u.PCGStaticMeshSpawnerSettings):continue
  selector=settings.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'))
  for entry in entries:
   d=entry.get_editor_property('descriptor');old=list(d.get_editor_property('override_materials'));new=[remap.get(m.get_path_name(),m) if m else m for m in old]
   if new!=old:d.set_editor_property('override_materials',new);entry.set_editor_property('descriptor',d);rules.append(str(d.get_editor_property('static_mesh')))
  selector.set_editor_property('mesh_entries',entries)
 assert ae.save_loaded_asset(g)
assert instances_snapshot(actors)==snap
for a in actors:
 now=fullsig(a)
 if 'materials' in before[a.get_name()]:now['materials']=before[a.get_name()]['materials']
 assert now==before[a.get_name()],a.get_actor_label()
assert ed.save_current_level()
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
(O/'apply-report.json').write_text(json.dumps(dict(changed=changed,pcg_rules=rules,actor_count=len(actors),instance_count=sum(v['count'] for v in snap.values()),geometry_collision_interaction_unchanged=True,layout_unchanged=True,shared_L1_L2_unchanged=True),ensure_ascii=False,indent=2),encoding='utf8')
u.log('L3_COLOR_STYLE_APPLY_OK '+str(len(changed)))
