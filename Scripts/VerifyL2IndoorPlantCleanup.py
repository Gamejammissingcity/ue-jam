import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();source=(r/'Scripts/RemoveL2IndoorPlants.py').read_text(encoding='utf-8-sig');exec(source[:source.index('removed={};')])
remaining=0
for a in sub.get_all_level_actors():
 if isinstance(a,u.StaticMeshActor) and isplant(a.static_mesh_component.static_mesh):remaining+=int(intersects(a.static_mesh_component.static_mesh,a.get_actor_transform()))
 for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
  if isplant(c.static_mesh):
   for i in range(c.get_instance_count()):remaining+=int(intersects(c.static_mesh,c.get_instance_transform(i,world_space=True)))
assert remaining==0,remaining
v=next(a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGRoadVerges'));comps=[c for c in v.get_components_by_class(u.InstancedStaticMeshComponent) if c.get_instance_count()>0];count=sum(c.get_instance_count() for c in comps);assert count==json.loads((out/'indoor-plant-cleanup.json').read_text())['pcg_instances_after'][v.get_name()],count
reportfile=out/'road-verges-report.json';report=json.loads(reportfile.read_text());report['instances']=count
mapping={'Grass_Common_Short':'ShortGrass','Grass_Common_Tall':'TallGrass','Clover_2':'Clover','Flower_3_Group':'Flowers','Fern_1':'Fern','Bush_Common':'Bush','Rock_Medium_1':'Rock','Pebble_Round_2':'Pebble'}
report['asset_counts']={mapping[c.static_mesh.get_name()[3:]]:c.get_instance_count() for c in comps};report['indoor_exclusion_applied']=True
if 'records' in report:report['records_before_indoor_filter']=report.pop('records')
reportfile.write_text(json.dumps(report,indent=2));(out/'indoor-plant-reload-check.json').write_text(json.dumps(dict(remaining_indoor_plants=remaining,road_verge_instances=count,map_reloaded=True)))
u.log('L2_INDOOR_PLANTS_RELOAD_OK')

