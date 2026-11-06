import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());out=r/'SourceArt/L2/ExteriorFinal';exec((r/'Scripts/AuditL2ExteriorPlaceholders.py').read_text());d=json.loads((r/'Artifacts/L2-exterior-placeholder-audit.json').read_text());report=json.loads((out/'report.json').read_text());excluded=set(report['render_surfaces_retained'])|set(report.get('intentional_placeholders',[]));remaining=[x for x in d if x['visible'] and not x['hidden_game'] and not any('CollisionOnly' in m for m in x['materials']) and x['actor'] not in excluded];assert not remaining,remaining
sc=u.get_editor_subsystem(u.EditorActorSubsystem);aa=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in aa}
assert by['DoctorBody'].static_mesh_component.static_mesh.get_name()==('Cube' if report.get('doctor_placeholder_restored') else 'SM_L2PlagueDoctor')
for path in ['/Game/Art/L2/PCGBuildings/PCG_L2_FacadeEdges','/Game/Art/L2/PCGBuildings/PCG_L2_OpenRoadFences','/Game/Art/L2/Detail/PCG_L2_StairAndFacadeDetail']:
 g=u.load_asset(path)
 for node in g.nodes:
  st=node.get_settings()
  if isinstance(st,u.PCGStaticMeshSpawnerSettings):
   for entry in st.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries'):
    mesh=entry.get_editor_property('descriptor').get_editor_property('static_mesh');assert not mesh or not mesh.get_path_name().startswith('/Engine/BasicShapes/'),path
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def hit(p,q):
 v=u.SystemLibrary.line_trace_single(world,u.Vector(*p),u.Vector(*q),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True);return next((x for x in v if isinstance(x,bool)),bool(v)) if isinstance(v,tuple) else v is not None
for i in range(27):
 y=-770+(i+.5)*32;z=(i+1)*20;assert hit((1430,y,z+1),(1430,y,z-2));assert not hit((1430,y,z+5),(1430,y,z+185))
assert not hit((110,500,100),(500,500,100));assert not hit((110,500,230),(500,500,230))
report.update(remaining_visible_placeholders=0,render_surface_count=len([x for x in d if x['actor'] in excluded and x['visible']]),pcg_source_verified=True,stair_and_doorway_checks=True);(out/'report.json').write_text(json.dumps(report,indent=2));u.log('L2_EXTERIOR_VERIFY_OK')
