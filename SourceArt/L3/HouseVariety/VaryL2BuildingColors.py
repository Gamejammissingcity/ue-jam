"""Coordinated architecture palettes while preserving the L1 stepped shader."""
import unreal as u,json,re,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
out=r/'SourceArt/L2/BuildingStyle';backup=r/'Artifacts/L2_before_building_color_variation.umap'
if not backup.exists():backup.write_bytes((r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
src=(r/'Scripts/UnifyL2BuildingStyle.py').read_text();exec(src[src.index('def vec'):src.index('actors=list')]);exec(src[src.index('def architecture'):src.index('for a in actors:\n for c')])
actors=list(sub.get_all_level_actors());protected={a.get_name():signature(a) for a in actors};base='/Game/Art/L2/BuildingStyle';master=u.load_asset(base+'/M_L1PaintedStructure')
# Each tuple is a complete wall/roof/timber pairing, using linear tint colors.
styles=[('Ivory',(.62,.53,.34),(.31,.075,.045),(.27,.14,.06),(.38,.24,.10)),('Sage',(.38,.47,.32),(.12,.18,.19),(.20,.16,.095),(.32,.27,.16)),('Ochre',(.67,.51,.27),(.38,.14,.065),(.28,.13,.055),(.40,.245,.10)),('Rose',(.61,.40,.31),(.245,.105,.12),(.24,.125,.08),(.35,.22,.13)),('Mist',(.40,.49,.51),(.12,.21,.255),(.22,.16,.10),(.34,.27,.175)),('Chalk',(.66,.62,.48),(.19,.235,.13),(.235,.17,.075),(.37,.285,.14))]
keys=['Wood','Wood_Light','Plaster','RoofTiles_Red','Stone_Dark','Stone_Light','Windows'];palettes=[]
for name,wall,roof,wood,trim in styles:
 colors={'Plaster':wall,'RoofTiles_Red':roof,'Wood':wood,'Wood_Light':trim,'Stone_Dark':(.17,.20,.20),'Stone_Light':(.34,.37,.33),'Windows':(.055,.14,.16)};palette={}
 for key in keys:
  target=base+'/Colors/MI_'+name+'_'+key;m=ae.load_asset(target) if ae.does_asset_exist(target) else ae.duplicate_asset(base+'/MI_L2_'+key,target)
  lib.set_material_instance_parent(m,master);lib.set_material_instance_vector_parameter_value(m,'Tint',u.LinearColor(*colors[key],1));lib.update_material_instance(m);ae.save_loaded_asset(m,only_if_is_dirty=False);palette[key]=m
 palettes.append(palette)
def role(m):
 if not m or not m.get_path_name().startswith(base):return None
 return next((k for k in keys if m.get_name().endswith('_'+k)),None)
def index(mesh):
 n=mesh.get_name();match=re.search(r'(?:Building|GableCap)(\d+)',n)
 return int(match.group(1))%len(styles) if match else None
layout=json.loads((r/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text())['placements']
def choice(a,mesh):
 i=index(mesh)
 if i is not None:return i
 label=a.get_actor_label()
 if 'Pharmacy' in label or label.startswith('L2Art_') or 'HerbalSign' in label or 'WindowBox' in label:return 0
 m=re.search(r'L2Town_House(\d+)',label)
 if m:return int(m.group(1))%len(styles)
 if 'NearWindow' in label or 'NearShutters' in label:
  p=a.get_actor_location();nearest=min(layout,key=lambda v:(p.x-v['x'])**2+(p.y-v['y'])**2);return nearest['template']%len(styles)
 return 0
changes=[];meshpal={};counts={s[0]:0 for s in styles}
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh or not architecture(a,c):continue
  i=choice(a,mesh)
  if index(mesh) is not None:meshpal[mesh]=i
  touched=False
  for slot in range(c.get_num_materials()):
   key=role(c.get_material(slot))
   if key:
    m=palettes[i][key];c.set_material(slot,m);changes.append([a.get_name(),c.get_name(),slot,m.get_path_name()]);touched=True
  if touched:counts[styles[i][0]]+=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1
for mesh,i in meshpal.items():
 for slot in range(len(mesh.static_materials)):
  key=role(mesh.get_material(slot))
  if key:mesh.set_material(slot,palettes[i][key])
 ae.save_loaded_asset(mesh,only_if_is_dirty=False)
graphs=[]
for a in actors:
 pc=a.get_component_by_class(u.PCGComponent)
 if not pc:continue
 g=pc.get_graph();dirty=False
 for node in g.nodes:
  st=node.get_settings()
  if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
  selector=st.get_editor_property('mesh_selector_parameters')
  if not isinstance(selector,u.PCGMeshSelectorWeighted):continue
  entries=list(selector.get_editor_property('mesh_entries'));changed=False
  for entry in entries:
   desc=entry.get_editor_property('descriptor');mesh=desc.get_editor_property('static_mesh')
   if not mesh or not any(c.static_mesh==mesh and architecture(a,c) for c in a.get_components_by_class(u.StaticMeshComponent)):continue
   i=choice(a,mesh);mats=list(desc.get_editor_property('override_materials')) or [mesh.get_material(j) for j in range(len(mesh.static_materials))]
   result=[palettes[i][role(m)] if role(m) else m for m in mats]
   desc.set_editor_property('override_materials',result);entry.set_editor_property('descriptor',desc);changed=True
  if changed:selector.set_editor_property('mesh_entries',entries);dirty=True
 if dirty:ae.save_loaded_asset(g,only_if_is_dirty=False);graphs.append(g.get_path_name())
assert {a.get_name():signature(a) for a in sub.get_all_level_actors()}==protected
assert all(v>0 for v in counts.values()),counts
assert ls.save_current_level()
(out/'color-variation-report.json').write_text(json.dumps(dict(styles=styles,style_component_instance_counts=counts,slots=len(changes),changes=changes,graphs=graphs,protected=protected,stepped_shader_unchanged=True),indent=2));u.log('L2_COLOR_VARIATION_OK '+str(counts));u.SystemLibrary.quit_editor()
