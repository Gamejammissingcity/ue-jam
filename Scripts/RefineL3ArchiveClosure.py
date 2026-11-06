import json
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveClosure'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);scene=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
a=next(a for a in scene.get_all_level_actors() if a.get_actor_label()=='L3ArchiveClosure_ContinuousRoof')
o,e=a.get_actor_bounds(False);assert abs(o.z-3460)<1
p=a.get_actor_location();a.set_actor_location(u.Vector(p.x,p.y,p.z+100),False,False)
o,e=a.get_actor_bounds(False)
assert abs(o.z-e.z-3020)<1
# Replace overlapping ceiling tiles with two continuous back-to-back reused panels.
ceilings=[x for x in scene.get_all_level_actors() if x.actor_has_tag('L3_ArchiveClosure') and 'Ceiling' in x.get_actor_label()]
assert len(ceilings)==374
for i,c in enumerate(ceilings[:2]):
 c.set_actor_label('L3ArchiveClosure_ContinuousCeiling_'+str(i))
 c.set_actor_rotation(u.Rotator(roll=180 if i==0 else 0),False)
 m=c.static_mesh_component.static_mesh;b=m.get_bounds().box_extent*2
 c.set_actor_scale3d(u.Vector(3404/b.x,2204/b.y,20/b.z))
 o2,e2=c.get_actor_bounds(False);p2=c.get_actor_location()
 c.set_actor_location(u.Vector(p2.x+22000-o2.x,p2.y+4200-o2.y,p2.z+(2990 if i==0 else 3005)-o2.z),False,False)
for c in ceilings[2:]:scene.destroy_actor(c)
assert ed.save_current_level()
report=json.loads((OUT/'report.json').read_text());report['new_actors']=41;report['ceiling_panels']=2;report['roof_bounds']['origin']=[o.x,o.y,o.z];report['roof_refinement']='Raised 100cm to prevent ceiling/rafter protrusions at eaves.'
import hashlib
report['after_map_sha256']=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest()
(OUT/'report.json').write_text(json.dumps(report,indent=2))
u.log('ARCHIVE_ROOF_REFINEMENT_OK')
