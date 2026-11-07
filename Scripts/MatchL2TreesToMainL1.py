import unreal as u,json,shutil,hashlib,colorsys
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/TreePalette';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary;assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
refs=json.loads((out/'main-reference.json').read_text())
def check_refs():
 for rec in refs['references']:assert hashlib.sha256((r/rec['path']).read_bytes()).hexdigest()==rec['sha256'],rec['path']
check_refs();aa=list(sc.get_all_level_actors())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d();return [round(v,4) for v in [*p.to_tuple(),q.pitch,q.yaw,q.roll,*s.to_tuple()]]+[a.get_actor_enable_collision()]+[str(t) for t in a.tags]
protected={a.get_name():sig(a) for a in aa};dest='/Game/Art/L2/TreePalette';source='/Game/Art/L1/Materials/MixedForest/MI_Common_Cool';leaf={};values={}
for name,gain in [('Dark',.78),('Middle',1.0),('Light',1.12)]:
 path=dest+'/MI_Tree_'+name;m=u.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset(source,path);assert m
 rec={}
 for param in ['BrightColor','MiddleColor','DarkColor']:
  c=lib.get_material_instance_vector_parameter_value(u.load_asset(source),param);rgb=[c.r,c.g,c.b];lum=sum(x*y for x,y in zip(rgb,[.2126,.7152,.0722]));new=[gain*(lum+.8*(x-lum)) for x in rgb];lib.set_material_instance_vector_parameter_value(m,param,u.LinearColor(*new,1));rec[param]=dict(rgb=new,saturation=colorsys.rgb_to_hsv(*new)[1])
 lib.update_material_instance(m);assert ae.save_loaded_asset(m,only_if_is_dirty=False);leaf[name]=m;values[name]=rec
path=dest+'/MI_Tree_Bark';bark=u.load_asset(path) if ae.does_asset_exist(path) else ae.duplicate_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree',path);assert bark;assert ae.save_loaded_asset(bark,only_if_is_dirty=False)
def palette(mesh):return ['Middle','Dark','Light'][(int(mesh.get_name().rsplit('_',1)[1])-1)%3]
def replacements(mesh):return [bark if 'Bark' in str(s.material_slot_name) else leaf[palette(mesh)] if 'Leaves' in str(s.material_slot_name) else s.material_interface for s in mesh.static_materials]
records=[];total=0
for a in aa:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh or not mesh.get_name().startswith(('SM_CommonTree_','SM_Pine_','SM_TwistedTree_')):continue
  before=[m.get_path_name() if m else '' for m in c.get_materials()];mats=replacements(mesh)
  for i,m in enumerate(mats):c.set_material(i,m)
  count=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1;total+=count;records.append(dict(actor=a.get_actor_label(),component=c.get_name(),mesh=mesh.get_path_name(),count=count,palette=palette(mesh),before=before,after=[m.get_path_name() for m in mats]))
assert total==32,total
graphs=[]
for gp in ['/Game/Art/L2/VegetationPilot/PCG_L2_VegetationPilot','/Game/Art/L2/CentralGreen/PCG_L2_DenseCentralGreen']:
 g=u.load_asset(gp);assert g;file=r/('Content/'+gp.removeprefix('/Game/')+'.uasset');backup=out/(g.get_name()+'.before.uasset')
 if not backup.exists():shutil.copy2(file,backup)
 count=0
 for node in g.nodes:
  st=node.get_settings()
  if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
  sel=st.get_editor_property('mesh_selector_parameters');entries=list(sel.get_editor_property('mesh_entries'))
  for entry in entries:
   desc=entry.get_editor_property('descriptor');mesh=desc.get_editor_property('static_mesh')
   if mesh and mesh.get_name().startswith(('SM_CommonTree_','SM_Pine_','SM_TwistedTree_')):desc.set_editor_property('override_materials',replacements(mesh));entry.set_editor_property('descriptor',desc);count+=1
  sel.set_editor_property('mesh_entries',entries)
 assert count==3,(gp,count);assert ae.save_loaded_asset(g,only_if_is_dirty=False);graphs.append(dict(path=gp,branches=count))
assert all(sig(a)==protected[a.get_name()] for a in sc.get_all_level_actors() if a.get_name() in protected);check_refs();assert ed.save_current_level();report=dict(reference=refs,source=source,tree_count=total,records=records,palette_values=values,graphs=graphs,protected=protected,geometry_and_collision_unchanged=True,l1_unchanged=True,reload_verified=False)
(out/'report.json').write_text(json.dumps(report,indent=2));assert ed.load_level('/Engine/Maps/Entry');assert ed.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sc.get_all_level_actors());assert all(sig(a)==protected[a.get_name()] for a in aa if a.get_name() in protected)
for rec in records:
 a=next(a for a in aa if a.get_actor_label()==rec['actor']);c=next(c for c in a.get_components_by_class(u.StaticMeshComponent) if c.get_name()==rec['component']);assert [m.get_path_name() for m in c.get_materials()]==rec['after'],rec
report['reload_verified']=True;(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_TREE_PALETTE_MATCHED_MAIN_OK trees='+str(total))
