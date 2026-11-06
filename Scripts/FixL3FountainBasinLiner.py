import unreal as u,json,hashlib
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainApply';BASE='/Game/Art/L3/Fountain'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);tools=u.AssetToolsHelpers.get_asset_tools()
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
by={a.get_actor_label():a for a in sc.get_all_level_actors()}
verts=[];faces=[]
for center,size in [((0,0,12),(630,630,12)),((-315,0,35),(10,640,70)),((315,0,35),(10,640,70)),((0,-315,35),(620,10,70)),((0,315,35),(620,10,70))]:
 n=len(verts)
 for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:verts.append(tuple(center[i]+[x,y,z][i]*size[i]/2 for i in range(3)))
 for f in [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]:faces.append(tuple(n+i+1 for i in f))
path=OUT/'MeshSources/SM_L3FountainBasinLiner.obj';path.write_text('\n'.join(['o BasinLiner']+['v %f %f %f'%v for v in verts]+['vt 0 0']+['f %d/1 %d/1 %d/1'%f for f in faces]))
task=u.AssetImportTask();task.filename=str(path);task.destination_path=BASE+'/Meshes';task.destination_name='SM_L3FountainBasinLiner';task.automated=True;task.replace_existing=True;task.save=True
opts=u.FbxImportUI();opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False;opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False;task.options=opts;tools.import_asset_tasks([task])
old=by['FountainBasin'];c=old.get_component_by_class(u.StaticMeshComponent);collision=c.get_collision_enabled();actorcollision=old.get_actor_enable_collision();c.set_visibility(False,False)
a=by.get('L3Art_Fountain_BasinLiner') or sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(5400,8500,0));a.set_actor_label('L3Art_Fountain_BasinLiner');a.set_folder_path('L3/Art/Mechanisms/Fountain')
a.static_mesh_component.set_static_mesh(u.load_asset(BASE+'/Meshes/SM_L3FountainBasinLiner'));a.static_mesh_component.set_material(0,c.get_material(0));a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.tags=[u.Name('Reality'),u.Name('NoCollision'),u.Name('L3_FountainLiner')]
assert c.get_collision_enabled()==collision and old.get_actor_enable_collision()==actorcollision
assert ed.save_current_level()
p=OUT/'report.json';r=json.loads(p.read_text());r.update(basin_graybox_render_hidden=True,original_basin_collision_preserved=True,basin_liner=a.get_actor_label(),added_actor_count=2,map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest());p.write_text(json.dumps(r,indent=2));u.log('L3_FOUNTAIN_LINER_OK')
