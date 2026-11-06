"""Correct archive bookshelf fronts and miniature material readability after close-view QA."""
import ast,json
from pathlib import Path
import unreal as u
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L3/ArchiveReuse';scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
tree=ast.parse((r/'Scripts/ApplyL3ReusableArt.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
actors=list(scene.get_all_level_actors());protected={a.get_name():sig(a) for a in actors if not a.actor_has_tag('L3_ArchiveReuse')};bylabel={a.get_actor_label():a for a in actors};report=json.loads((out/'report.json').read_text())
for x in [20700,21300,22900,23500]:
 a=bylabel['L3Archive_Bookcase_'+str(x)];o,e=a.get_actor_bounds(False);center=o;bottom=o.z-e.z;a.set_actor_rotation(u.Rotator(yaw=180),False);o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+center.x-o.x,p.y+center.y-o.y,p.z+bottom-o.z+e.z),False,False)
for name,model,style,x in [('MapOldShop','SM_CC0_House_1','Ivory',21600),('MapNewShop','SM_CC0_Inn','Mist',22400)]:
 a=bylabel['L3Archive_'+name];c=a.static_mesh_component;m=load('/Game/Art/L1/Meshes/StructureRepair/'+model);c.set_editor_property('override_materials',[]);c.set_static_mesh(m)
 for i,slot in enumerate(m.static_materials):
  key=str(slot.get_editor_property('imported_material_slot_name'));role=next((n for n in ['Wood_Light','Wood','Stone_Dark','Stone_Light','Windows','Plaster','RoofTiles_Red'] if key.startswith(n)),'RoofTiles_Red' if 'Roof' in key else 'Plaster');c.set_material(i,load('/Game/Art/L2/BuildingStyle/Colors/MI_'+style+'_'+role))
 b=m.get_bounds().box_extent*2;k=min(140/b.x,140/b.y,100/b.z);a.set_actor_scale3d(u.Vector(k,k,k));a.set_actor_rotation(u.Rotator(),False);o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+x-o.x,p.y+4800-o.y,p.z+2290-o.z+e.z),False,False)
for record in report['actors']:
 a=bylabel[record['actor']];record.update(mesh=a.static_mesh_component.static_mesh.get_path_name(),position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d()),yaw=a.get_actor_rotation().yaw)
assert all(sig(a)==protected[a.get_name()] for a in actors if not a.actor_has_tag('L3_ArchiveReuse'))
assert ed.save_current_level();report['close_view_refinement']='Four bookcases face the reading room; miniatures use tested Inn/House_1 geometry and Ivory/Mist palettes.';(out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_ARCHIVE_REFINEMENT_OK')
