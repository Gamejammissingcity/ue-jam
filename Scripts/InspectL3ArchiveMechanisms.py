"""Read-only archive mechanism completeness audit on the current saved map."""
import unreal as u,json,ast,re,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/ArchiveMechanismAudit';O.mkdir(parents=True,exist_ok=True)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());labels={a.get_actor_label():a for a in actors};missing=[];checks=[]
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
def rounded(v):
 if isinstance(v,float):return round(v,3)
 if isinstance(v,list):return [rounded(x) for x in v]
 if isinstance(v,dict):return {k:rounded(x) for k,x in v.items()}
 return v
baseline=json.loads((R/'SourceArt/L3/TargetReuse/protected-before.json').read_text());expected=['EvidenceL1','EvidenceL2','ArchiveMap','ChoiceWest','ChoiceEast','ChoiceMarket','ArchiveReturn','M9','CP8','FinalWest','FinalEast','FinalMarket'];native={}
for name in expected:
 found=[]
 for a in actors:
  if not isinstance(a,(u.WML3Block,u.WML3Point)):continue
  if str(a.get_editor_property('id'))==name:found.append(a)
 if len(found)!=1:missing.append(name+': native count '+str(len(found)));continue
 a=found[0];native[name]=a;fullsig(a);state=fullsig(a);same=a.get_name() in baseline and norm(rounded(state))==norm(rounded(baseline[a.get_name()]));p=a.get_actor_location();entry=dict(id=name,object=a.get_name(),type=a.get_class().get_name(),position=xyz(p),configuration_unchanged=same)
 if not same:missing.append(name+': native configuration differs')
 if name.startswith('Final'):
  c=a.get_component_by_class(u.StaticMeshComponent);entry.update(hit_proxy_preserved=bool(c and c.static_mesh and a.get_editor_property('target')),proxy_visible=c.is_visible() if c else None)
  if not entry['hit_proxy_preserved']:missing.append(name+': missing hit proxy')
 if name in ['EvidenceL1','EvidenceL2','ArchiveMap']:
  entry['text']=str(a.get_editor_property('text'))
  if not entry['text']:missing.append(name+': empty evidence')
 checks.append(entry)
interior=[a for a in actors if a.actor_has_tag('L3_ArchiveInterior')];archive_report=json.loads((R/'SourceArt/L3/ArchiveInterior/report.json').read_text());expected_visuals=[r['label'] for r in archive_report['actors']];visuals=[]
for label in expected_visuals:
 a=labels.get(label)
 if not a:missing.append(label+': actor missing');continue
 components=[]
 for c in a.get_components_by_class(u.StaticMeshComponent):
  valid=bool(c.static_mesh and c.is_visible() and not c.get_editor_property('hidden_in_game'));materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())];valid=valid and all(m and 'WorldGridMaterial' not in m for m in materials)
  if not valid:missing.append(label+': mesh hidden/missing/material invalid')
  components.append(dict(mesh=c.static_mesh.get_path_name() if c.static_mesh else None,visible=c.is_visible(),collision=str(c.get_collision_enabled()),materials=materials))
 visuals.append(dict(label=label,components=components))
for a in interior:
 fullsig(a);state=fullsig(a)
 if a.get_name() not in baseline or norm(rounded(state))!=norm(rounded(baseline[a.get_name()])):missing.append(a.get_actor_label()+': archive appearance configuration differs')
 if isinstance(a,u.TextRenderActor) and (not a.text_render.is_visible() or not str(a.text_render.get_editor_property('text'))):missing.append(a.get_actor_label()+': sign text missing/hidden')
if len(interior)!=archive_report['new_actors']:missing.append('archive interior actor count differs')
# Existing furniture and miniature map assets which carry the evidence presentation.
for prefix,count in [('L3Archive_EvidenceDesk_',2),('L3Archive_EvidenceScroll_',2),('L3Archive_MapDeck_',28),('L3Archive_MapBridge_',12),('L3Archive_MapOldShop',2),('L3Archive_MapNewShop',2)]:
 found=[a for a in actors if a.get_actor_label().startswith(prefix)]
 checks.append(dict(visual_prefix=prefix,expected=count,found=len(found)))
 if len(found)!=count:missing.append(prefix+': furniture count differs '+str(len(found)))
 for a in found:
  c=a.get_component_by_class(u.StaticMeshComponent)
  if not c or not c.static_mesh or not c.is_visible():missing.append(a.get_actor_label()+': furniture invisible')
for name in ['ArchiveReturn','M9']:
 water=labels.get('L3Art_'+name+'_Water');c=water.get_component_by_class(u.StaticMeshComponent) if water else None
 valid=bool(c and c.static_mesh and c.is_visible() and c.get_material(0));checks.append(dict(water=name,visible=valid,material=c.get_material(0).get_path_name() if valid else None))
 if not valid:missing.append(name+': water missing')
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';sha=hashlib.sha256(mp.read_bytes()).hexdigest();last=json.loads((R/'SourceArt/L3/TargetReuse/report.json').read_text());route=(R/'Saved/TargetReuseRoute.log').read_text(errors='replace');same_map=sha==last['map_sha256'];route_ok='L3_FULL_ROUTE_COMPLETE' in route and 'WM_TEST FAIL' not in route and same_map
if not route_ok:missing.append('latest complete-route evidence does not match current map')
report=dict(map_sha256=sha,read_only=True,native_mechanisms=checks,archive_interior_actors=len(interior),expected_archive_interior_actors=archive_report['new_actors'],visuals=visuals,missing=missing,latest_full_route_matches_current_map=route_ok,full_route_pass=route.count('WM_TEST PASS'),full_route_fail=route.count('WM_TEST FAIL'))
(O/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));u.log('ARCHIVE_MECHANISM_AUDIT missing='+str(len(missing)));assert not missing,missing
