import unreal as u,json,math
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');actors=list(sub.get_all_level_actors());d=json.loads((r/'SourceArt/L2/PCGBuildings/streetfront-report.json').read_text())
steps=[a for a in actors if a.actor_has_tag('L2PCGStairDetail')];assert len(steps)==1
assert sum(c.get_instance_count() for c in steps[0].get_components_by_class(u.InstancedStaticMeshComponent))==145
u.log('L2_STAIR_DETAIL_RELOAD_OK 145')
for tag,name in [('L2PCGBackgroundTown','background-town-report.json'),('L2PCGTownEnclosure','town-enclosure-report.json')]:
 v=next(a for a in actors if a.actor_has_tag(tag));report=json.loads((r/'SourceArt/L2/PCGBuildings'/name).read_text());actual=[c.get_instance_transform(i,world_space=True) for c in v.get_components_by_class(u.InstancedStaticMeshComponent) for i in range(c.get_instance_count())]
 assert len(actual)==len(report['placements'])
 for p in report['placements']:
  assert any(math.hypot(t.translation.x-p['x'],t.translation.y-p['y'])<1 and abs((t.rotation.rotator().yaw-p['yaw']+180)%360-180)<.1 for t in actual)
u.log('L2_REAR_ARC_RELOAD_OK 94 reoriented buildings')
raised=[p for p in d['placements'] if 'terrace_rise_cm' in p];assert len(raised)==3
body=next(a for a in actors if a.actor_has_tag('L2PCGBuildings'));caps=next(a for a in actors if a.actor_has_tag('L2PCGGableClosures'));road=next(a for a in actors if a.actor_has_tag('L2PCGRoadVerges'))
def transforms(a):return [c.get_instance_transform(i,world_space=True) for c in a.get_components_by_class(u.InstancedStaticMeshComponent) for i in range(c.get_instance_count())]
bt=transforms(body);ct=transforms(caps);assert len(bt)==64 and len(ct)==269
for p in raised:
 for points in [bt,ct]:assert any(math.hypot(t.translation.x-p['x'],t.translation.y-p['y'])<1 and abs(t.translation.z-p['z'])<1 for t in points)
assert len(transforms(road))==json.loads((r/'SourceArt/L2/PCGBuildings/road-verges-report.json').read_text())['instances']
props=[a for a in actors if a.actor_has_tag('L2Priority23')];assert all(not a.get_actor_enable_collision() for a in props)
materials={c.get_material(0).get_name() for c in road.get_components_by_class(u.InstancedStaticMeshComponent) if c.get_instance_count()>0};assert any('GrayGreen' in m for m in materials) and any('Dry' in m for m in materials)
(r/'SourceArt/L2/Priority23/reload-check.json').write_text(json.dumps(dict(raised_buildings=3,gable_alignment=True,pcg_buildings=64,gable_instances=269,road_verge_instances=len(transforms(road)),decorations=len(props),new_collision=False,foliage_materials=sorted(materials)),indent=2));u.log('L2_PRIORITY23_RELOAD_OK')
exec((r/'Artifacts/CaptureL2RearArc.py').read_text(encoding='utf-8-sig'),globals())


