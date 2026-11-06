"""Replace the enclosed L2 courtyard dressing with road verges and L1 nature assets."""
import unreal as u, json, math, random, hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
mapfile=root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap'
backup=root/'Artifacts/L2_before_soft_edges.umap'
if not backup.exists():backup.write_bytes(mapfile.read_bytes())
actors=list(sub.get_all_level_actors());tag='L2SoftTownEdges'
remove=[a for a in actors if a.actor_has_tag(tag) or (a.actor_has_tag('L2TownExtension') and a.get_actor_label().startswith(('L2Town_CourtyardStoneWall','L2Town_CourtyardFence')))]
def signature(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return ([round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]],a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)])
protected={a.get_name():signature(a) for a in actors if a not in remove}
removed=len(remove)
for a in remove:sub.destroy_actor(a)
ground=next(a for a in actors if a.get_actor_label()=='Courtyard');center,ext=ground.get_actor_bounds(False)
x0,x1=center.x-ext.x,center.x+ext.x;y0,y1=center.y-ext.y,center.y+ext.y;top=center.z+ext.z
rng=random.Random(321103);created=[];used=set()
def add(name,path,pos,size,yaw=0,mat=None):
 mesh=u.load_asset(path);assert mesh,path
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label('L2Soft_'+name);a.set_folder_path('L2/EnvironmentExtension/SoftEdges');a.tags=[u.Name(tag),u.Name('NoCollision')]
 c=a.static_mesh_component;c.set_static_mesh(mesh);e=mesh.get_bounds().box_extent
 a.set_actor_scale3d(u.Vector(*[size[i]/max([e.x,e.y,e.z][i]*2,.01) for i in range(3)]))
 b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(pos[0]-b.x,pos[1]-b.y,pos[2]-(b.z-e.z)),False,False)
 a.set_actor_enable_collision(False);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(True)
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,u.load_asset(mat))
 used.add(path);created.append(a);return a
base='/Game/Art/L2/SoftEdges';out=root/'SourceArt/L2/SoftEdges';out.mkdir(parents=True,exist_ok=True)
tools=u.AssetToolsHelpers.get_asset_tools()
roadmat='/Game/Art/L2/Town/Materials/M_Town_StoneRoad'
soilmat='/Game/Art/L1/Materials/NatureCel/MI_Ground_Soil'
# Four tapered, gently curved approaches, with broken stone margins instead of a wall ring.
roads=[((x0+180,center.y-650),(x0-1000,center.y-900),540),((x1-180,center.y+500),(2500,center.y+800),580),((center.x-400,y0+150),(center.x-650,-2500),650),((center.x+100,y1-150),(center.x+400,2400),620)]
for ri,(start,end,width) in enumerate(roads):
 verts=[];faces=[];dx=end[0]-start[0];dy=end[1]-start[1];length=math.hypot(dx,dy);nx=-dy/length;ny=dx/length
 for j in range(17):
  t=j/16;curve=math.sin(t*math.pi)*75;w=width*(.5+.07*math.sin(t*9+ri));z=top+1-(top+35)*t
  for side in [-1,1]:
   jitter=math.sin(j*2.1+side+ri)*23
   verts.append((start[0]+dx*t+nx*(curve+side*(w+jitter)),start[1]+dy*t+ny*(curve+side*(w+jitter)),z))
 for j in range(16):
  a=j*2+1;faces.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
 lines=['o SoftRoad']+['v %.4f %.4f %.4f'%v for v in verts]+['vt %.4f %.4f'%(v[0]/320,v[1]/320) for v in verts]+['f '+' '.join(str(v)+'/'+str(v) for v in f) for f in faces]
 file=out/('SM_SoftRoad%d.obj'%ri);file.write_text(chr(10).join(lines),encoding='utf8')
 task=u.AssetImportTask();task.filename=str(file);task.destination_path=base+'/Meshes';task.destination_name='SM_SoftRoad%d'%ri;task.automated=True;task.save=True;task.replace_existing=True
 opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;task.options=opt
 tools.import_asset_tasks([task]);assert task.imported_object_paths
 mesh=u.load_asset(task.imported_object_paths[0]);a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.set_actor_label('L2Soft_Road%d'%ri);a.set_folder_path('L2/EnvironmentExtension/SoftEdges');a.tags=[u.Name(tag),u.Name('NoCollision')];a.static_mesh_component.set_static_mesh(mesh);a.static_mesh_component.set_material(0,u.load_asset(roadmat));a.static_mesh_component.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False);created.append(a)
 # Loose stones and small grass groups on alternating sides, leaving the road center readable.
 for j in range(8):
  t=(j+.5)/8;side=(-1 if j%2 else 1);offset=width*.55+rng.uniform(15,85);x=start[0]+dx*t+nx*offset*side;y=start[1]+dy*t+ny*offset*side;z=top-(top+35)*t
  for k in range(2):
   add('RoadPebble%d_%d_%d'%(ri,j,k),'/Game/Art/Quaternius/Nature/Meshes/SM_Pebble_Round_'+str(1+k%3),(x+rng.uniform(-35,35),y+rng.uniform(-35,35),z),(rng.uniform(18,35),rng.uniform(14,28),rng.uniform(6,14)),rng.uniform(0,360),'/Game/Art/L1/Materials/NatureCel/MI_Nature_PathRocks')
  for k in range(3):
   add('RoadGrass%d_%d_%d'%(ri,j,k),'/Game/Art/Quaternius/Nature/Meshes/SM_Grass_Common_Short',(x+rng.uniform(-60,60),y+rng.uniform(-60,60),z),(rng.uniform(45,85),rng.uniform(45,85),rng.uniform(25,45)),rng.uniform(0,360),'/Game/Art/L1/Materials/NatureCel/MI_Nature_Grass')
# Discontinuous planting islands replace the old perimeter, with broad gaps between groups.
spots=[(x0+100,y0+300),(x0-100,center.y+250),(x0+80,y1-260),(center.x-550,y1-50),(x1-80,y1-250),(x1+100,center.y-550),(x1-90,y0+350),(center.x+450,y0-60)]
for i,(x,y) in enumerate(spots):
 z=top if x0<x<x1 and y0<y<y1 else -36
 add('SoilIsland%d'%i,'/Engine/BasicShapes/Sphere',(x,y,z-8),(rng.uniform(210,340),rng.uniform(140,220),16),rng.uniform(0,360),soilmat)
 for j in range(5):
  add('EdgeGrass%d_%d'%(i,j),'/Game/Art/Quaternius/Nature/Meshes/SM_Grass_Common_Short',(x+rng.uniform(-95,95),y+rng.uniform(-55,55),z),(rng.uniform(60,100),rng.uniform(50,90),rng.uniform(30,55)),rng.uniform(0,360),'/Game/Art/L1/Materials/NatureCel/MI_Nature_Grass')
 for j in range(2):
  add('EdgeRock%d_%d'%(i,j),'/Game/Art/Quaternius/Nature/Meshes/SM_Rock_Medium_'+str(j+1),(x+rng.uniform(-120,120),y+rng.uniform(-70,70),z-6),(rng.uniform(35,65),rng.uniform(30,60),rng.uniform(20,40)),rng.uniform(0,360),'/Game/Art/L1/Materials/NatureCel/MI_Nature_Rocks')
for a in sub.get_all_level_actors():
 if a.get_name() in protected:assert signature(a)==protected[a.get_name()],a.get_actor_label()
assert all(not a.get_actor_enable_collision() for a in created)
assert ls.save_current_level()
report=dict(removed_fence_and_wall_actors=removed,new_visual_actors=len(created),connecting_roads=4,planting_islands=len(spots),l1_reused_meshes=sorted(used),preserved_actor_count=len(protected),gameplay_and_collision_unchanged=True,courtyard_bounds=[x0,x1,y0,y1,top])
(root/'Artifacts/L2-soft-edges-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('L2_SOFT_EDGES_OK '+str(report))

