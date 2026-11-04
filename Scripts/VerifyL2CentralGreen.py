import unreal as u,json
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();r=R;ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
d=json.loads((R/'SourceArt/L2/CentralGreen/report.json').read_text());src=(R/'Scripts/UnifyL2BuildingStyle.py').read_text();exec(src[src.index('def vec'):src.index('actors=list')]);actors=list(sub.get_all_level_actors());assert {a.get_name():signature(a) for a in actors if a.get_name() in d['protected']}==d['protected']
v=next(a for a in actors if a.actor_has_tag('L2DenseCentralGreen'));cs=v.get_components_by_class(u.InstancedStaticMeshComponent);assert sum(c.get_instance_count() for c in cs)==d['instances'];assert all(c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for c in cs)
result=dict(trees=d['trees'],shrubs_and_ferns=d['shrubs_and_ferns'],reloaded_instances=d['instances'],new_vegetation_collision=False,existing_transforms_and_collision_preserved=True)
(R/'SourceArt/L2/CentralGreen/reload-check.json').write_text(json.dumps(result,indent=2));u.log('L2_CENTRAL_GREEN_RELOAD_OK '+str(result))
capture=(R/'Artifacts/CaptureL2Village.py').read_text(encoding='utf-8-sig');prefix=capture[:capture.index('views=')];suffix=capture[capture.index('index=0'):]
views=[('L2Green_Overview',(-3600,-4300,3300),(0,0,200)),('L2Green_Street',(-2200,2400,240),(1600,2500,220)),('L2Green_Pharmacy',(-1100,420,230),(500,450,350)),('L2Green_North',(-1900,1700,230),(-500,2800,240)),('L2Green_South',(-1900,-1700,230),(-500,-2800,240))]
exec(prefix+suffix,globals())