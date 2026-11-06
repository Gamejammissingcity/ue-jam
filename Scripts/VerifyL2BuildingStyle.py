import unreal as u,json,hashlib
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
d=json.loads((r/'SourceArt/L2/BuildingStyle/report.json').read_text());source=(r/'Scripts/UnifyL2BuildingStyle.py').read_text();exec(source[source.index('def vec'):source.index('actors=list')])
actors=list(sub.get_all_level_actors());actual={a.get_name():signature(a) for a in actors};assert actual==d['protected'],{k:[v,actual.get(k)] for k,v in d['protected'].items() if actual.get(k)!=v}
assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==h for p,h in d['l1_hashes'].items())
from collections import Counter
expected=Counter((label,component,slot,new) for label,component,slot,old,new in d['changes'])
current=Counter()
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  for i in range(c.get_num_materials()):
   m=c.get_material(i)
   if m:current[(a.get_actor_label(),c.get_name(),i,m.get_path_name())]+=1
missing=expected-current;assert not missing,dict(missing)
lib=u.MaterialEditingLibrary
getcode=lambda m:sorted(set(e.get_editor_property('code') for e in lib.get_material_expressions(m) if isinstance(e,u.MaterialExpressionCustom)))
master=u.load_asset('/Game/Art/L2/BuildingStyle/M_L1PaintedStructure');assert getcode(master)==getcode(u.load_asset(d['master_source']))
assert master.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
assert master.get_editor_property('used_with_instanced_static_meshes')
result=dict(reloaded_material_slots=len(d['changes']),actors_changed=d['actors_changed'],template_meshes=d['template_meshes'],pcg_graphs=len(d['pcg_graphs']),l1_shader_identical=True,l1_originals_unchanged=True,all_actor_transforms_and_collision_unchanged=True,bands=d['bands'])
(r/'SourceArt/L2/BuildingStyle/reload-check.json').write_text(json.dumps(result,indent=2));u.log('L2_BUILDING_STYLE_RELOAD_OK '+str(result))
capture=(r/'Artifacts/CaptureL2Village.py').read_text(encoding='utf-8-sig');prefix=capture[:capture.index('views=')];suffix=capture[capture.index('index=0'):]
views=[('L2Style_Pharmacy',(-1100,420,230),(500,450,350)),('L2Style_Street',(-2200,2400,240),(1600,2500,220)),('L2Style_Overview',(-3600,-4300,3300),(0,0,200)),('L2Style_Facades',(-1800,-1700,300),(-400,-2800,500)),('L2Style_Attic',(600,600,690),(1600,1000,740))]
exec(prefix+suffix,globals())