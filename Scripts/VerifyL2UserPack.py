import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');aa=list(sub.get_all_level_actors());new=[a for a in aa if a.actor_has_tag('L2UserPackArt')];assert len(new)==5;stair=next(a for a in new if a.get_actor_label()=='L2Pack_InteriorStairs');assert stair.static_mesh_component.static_mesh.get_name()=='SM_L2AuthoredTreads27';assert all(not a.get_actor_enable_collision() for a in new)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def trace(a,b):
 result=u.SystemLibrary.line_trace_single(world,u.Vector(*a),u.Vector(*b),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
 if isinstance(result,tuple):return next((x for x in result if isinstance(x,bool)),bool(result))
 return result is not None
for i in range(27):
 y=-770+(i+.5)*32;z=(i+1)*20;assert trace((1430,y,z+1),(1430,y,z-2));assert not trace((1430,y,z+5),(1430,y,z+185))
assert not trace((110,500,100),(500,500,100))
(r/'SourceArt/L2/UserPack/verification.json').write_text(json.dumps(dict(reload_verified=True,display_parts=5,stair_treads=27,stair_headroom=27,door_clear=True,stair_mesh=stair.static_mesh_component.static_mesh.get_path_name()),indent=2));u.log('L2_USERPACK_VERIFY_OK')
