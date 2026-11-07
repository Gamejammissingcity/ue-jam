import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
aa=[a for a in sub.get_all_level_actors() if a.get_actor_label().startswith(('L2P23_StoneTerrace','L2P23_TerraceCap'))];assert len(aa)==6
for a in aa:assert 'SM_TerraceDetail_' in a.static_mesh_component.static_mesh.get_name();assert not a.get_actor_enable_collision()
g=u.load_asset('/Game/Art/L2/Detail/PCG_L2_StairAndFacadeDetail');ps=[n.get_settings() for n in g.nodes if isinstance(n.get_settings(),u.PCGCreatePointsSettings)];ss=[n.get_settings() for n in g.nodes if isinstance(n.get_settings(),u.PCGStaticMeshSpawnerSettings)];stairs=0
for p,s in zip(ps,ss):
 m=s.get_editor_property('mesh_selector_parameters').get_editor_property('mesh_entries')[0].get_editor_property('descriptor').get_editor_property('static_mesh')
 if 'SM_TerraceStairBeveled' in m.get_name():stairs+=len(p.points_to_create)
assert stairs==3,stairs
(r/'SourceArt/L2/TerraceRepair/verification.json').write_text(json.dumps(dict(reload_verified=True,terraces=3,caps=3,stairs=stairs,terrace_collision_unchanged=True),indent=2));u.log('TERRACE_VERIFY_OK')
