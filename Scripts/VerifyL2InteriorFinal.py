import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir());exec((r/'Scripts/AuditL2InteriorPlaceholders.py').read_text())
d=json.loads((r/'Artifacts/L2-interior-placeholder-audit.json').read_text());remaining=[x for x in d if x['basic'] and x['inside'] and x['visible'] and not x['hidden_game'] and not any('CollisionOnly' in m for m in x['materials'])];assert not remaining,remaining
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def hit(p,q):
 v=u.SystemLibrary.line_trace_single(world,u.Vector(*p),u.Vector(*q),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
 return next((x for x in v if isinstance(x,bool)),bool(v)) if isinstance(v,tuple) else v is not None
for i in range(27):
 y=-770+(i+.5)*32;z=(i+1)*20;assert hit((1430,y,z+1),(1430,y,z-2)),i;assert not hit((1430,y,z+5),(1430,y,z+185)),i
assert not hit((110,500,100),(500,500,100));assert not hit((110,500,230),(500,500,230))
p=r/'SourceArt/L2/InteriorFinal/report.json';report=json.loads(p.read_text());report.update(visible_basic_meshes_remaining=0,treads_checked=27,headroom_checked=27,doorway_clear=True);p.write_text(json.dumps(report,indent=2));u.log('L2_INTERIOR_FINAL_VERIFY_OK')
