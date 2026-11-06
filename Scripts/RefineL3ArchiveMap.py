"""Restore relief-map vertical separation; preserve all original gameplay and XY semantics."""
import ast,json
from pathlib import Path
import unreal as u
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L3/ArchiveReuse';scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((r/'Scripts/ApplyL3ReusableArt.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
actors=list(scene.get_all_level_actors());protected={a.get_name():sig(a) for a in actors if not a.actor_has_tag('L3_ArchiveReuse')};bylabel={a.get_actor_label():a for a in actors};report=json.loads((out/'report.json').read_text())
assert 'L3Archive_MapOldShop_Plinth' not in bylabel,'Already refined'
river=bylabel['L3Archive_MapRiver'];river.set_actor_scale3d(u.Vector(.9,6,.15));river.set_actor_location(u.Vector(22000,5000,2280),False,False)
dark=load('/Game/Art/L1/Materials/StructureRepair/MI_Inn_Wood');plain=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber');floor=load('/Game/Art/L2/Quaternius/Meshes/Village/SM_Floor_WoodDark')
for i in range(12):
 a=bylabel['L3Archive_MapBridge_'+str(i)];o,e=a.get_actor_bounds(False);cx,cy=o.x,o.y;s=a.get_actor_scale3d();s.z=40/(a.static_mesh_component.static_mesh.get_bounds().box_extent.z*2);a.set_actor_scale3d(s);o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+cx-o.x,p.y+cy-o.y,p.z+2280-o.z+e.z),False,False);a.static_mesh_component.set_material(0,dark)
for name,x in [('MapOldShop',21600),('MapNewShop',22400)]:
 a=bylabel['L3Archive_'+name];o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x,p.y,p.z+2290-(o.z-e.z)),False,False)
 a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L3Archive_'+name+'_Plinth');a.set_folder_path('L3/Art/ArchiveReuse/Map');a.tags=[u.Name('L3_ArchiveReuse'),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False);c=a.static_mesh_component;c.set_static_mesh(floor);c.set_material(0,plain);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 b=floor.get_bounds().box_extent*2;a.set_actor_scale3d(u.Vector(140/b.x,140/b.y,39.5/b.z));o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+x-o.x,p.y+4800-o.y,p.z+2250.5-o.z+e.z),False,False)
 report['actors'].append(dict(actor=a.get_actor_label(),mesh=floor.get_path_name(),category='Map',position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d())))
allactors=list(scene.get_all_level_actors());bylabel={a.get_actor_label():a for a in allactors}
for record in report['actors']:
 a=bylabel[record['actor']];record.update(position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d()))
assert all(sig(a)==protected[a.get_name()] for a in actors if not a.actor_has_tag('L3_ArchiveReuse'))
assert ed.save_current_level();report['new_actors']+=2;report['map_relief_refinement']='Original river/bridge relief heights restored; XY and clue logic unchanged.';(out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_ARCHIVE_MAP_RELIEF_OK')
