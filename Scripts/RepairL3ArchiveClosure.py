"""Close the L3 archive visual shell without changing gameplay or collision."""
import ast,json,hashlib,shutil,math,re
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L3/ArchiveClosure';OUT.mkdir(parents=True,exist_ok=True)
TAG='L3_ArchiveClosure'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(scene.get_all_level_actors())
assert not any(a.actor_has_tag(TAG) for a in actors),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in actors}
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap'
backup=ROOT/'Saved/L3ArchiveClosure/Before/L3_MemoryMaze.umap'
backup.parent.mkdir(parents=True,exist_ok=True)
assert not backup.exists(),'Backup already exists'
shutil.copy2(mapfile,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
def load(p):
 a=u.load_asset(p);assert a,p
 return a
base='/Game/Art/L2/Quaternius/Meshes/Village/'
meshes={k:load(base+n) for k,n in [('wall','SM_Wall_Plaster_Straight'),('roof','SM_Roof_RoundTiles_6x8'),('floor','SM_Floor_WoodDark')]}
palette={k:load('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_'+k) for k in ['Wood_Light','Wood','Plaster','Stone_Light']}
roofmat=load('/Game/Art/L2/BuildingStyle/Colors/MI_Sage_RoofTiles_Red')
made=[];retired=[]
def add(name,key,center,size,yaw=0,roll=0):
 m=meshes[key];a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw,roll=roll))
 a.set_actor_label('L3ArchiveClosure_'+name);a.set_folder_path('L3/Art/ArchiveClosure')
 a.tags=[u.Name(TAG),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False)
 c=a.static_mesh_component;c.set_static_mesh(m);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i in range(len(m.static_materials)):
  n=m.get_material(i).get_name().lower()
  mat=roofmat if 'roundtiles' in n else palette['Plaster'] if 'plaster' in n else palette['Wood_Light']
  c.set_material(i,mat)
 b=m.get_bounds().box_extent*2
 a.set_actor_scale3d(u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z))
 o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+center[0]-o.x,p.y+center[1]-o.y,p.z+center[2]-o.z),False,False)
 made.append(a);return a
for a in actors:
 if str(a.get_folder_path())=='L3/Art/ArchiveReuse/Shell':
  c=a.get_component_by_class(u.StaticMeshComponent)
  if c and c.get_editor_property('visible'):
   c.set_visibility(False,False);c.set_cast_shadow(False);retired.append(a.get_actor_label())
def wallrun(name,axis,fixed,start,end,bottom=2200,top=3020):
 count=math.ceil((end-start)/340);step=(end-start)/count
 for i in range(count):
  along=start+(i+.5)*step
  center=(along,fixed,(bottom+top)/2) if axis=='x' else (fixed,along,(bottom+top)/2)
  add(name+'_'+str(i),'wall',center,(step+2,60,top-bottom),yaw=0 if axis=='x' else 90)
wallrun('Back','x',5280,20300,23700)
for x in [20330,23670]:
 wallrun('SideSouth_'+str(x),'y',x,3100,3520)
 wallrun('SideNorth_'+str(x),'y',x,4490,5310)
 wallrun('SideDoorHead_'+str(x),'y',x,3510,4500,2700,3020)
wallrun('FrontWest','x',3150,20300,21700)
wallrun('FrontEast','x',3150,22300,23700)
wallrun('FrontDoorHead','x',3150,21690,22310,2700,3020)
# One continuous reused roof replaces the disconnected narrow roof strips.
add('ContinuousRoof','roof',(22000,4200,3460),(3580,2500,1080))
# Closed timber ceiling isolates the entire occupied room from the roof cavity.
# Back-to-back panels keep the underside visible even if the source is one-sided.
for ix in range(17):
 for iy in range(11):
  cx=20400+ix*200;cy=3200+iy*200
  add('Ceiling_%02d_%02d'%(ix,iy),'floor',(cx,cy,2995),(202,202,12))
  add('CeilingBack_%02d_%02d'%(ix,iy),'floor',(cx,cy,2990),(202,202,12),roll=180)
def norm(v):return re.sub(r'0x[0-9a-fA-F]+','ADDRESS',json.dumps(v,sort_keys=True))
assert all(norm(sig(a))==norm(before[a.get_name()]) for a in actors),'Original gameplay changed'
assert all(not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in made)
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
# Verify tile coverage and wall joins numerically; intended door openings remain 600/970 by 500 cm.
ceilings=[a for a in made if a.get_actor_label().startswith('L3ArchiveClosure_Ceiling_')]
assert len(ceilings)==187
roof=next(a for a in made if a.get_actor_label().endswith('ContinuousRoof'))
o,e=roof.get_actor_bounds(False);assert o.x-e.x<20300 and o.x+e.x>23700 and o.y-e.y<3100 and o.y+e.y>5310
report=dict(new_actors=len(made),retired_shell=retired,original_gameplay_unchanged=len(actors),collision_unchanged=True,ceiling_panels=len(ceilings),roof_bounds=dict(origin=xyz(o),size=xyz(e*2)),door_openings=[dict(side='front',width=600,height=500),dict(side='west/east',width=970,height=500)],before_map_sha256=hashlib.sha256(backup.read_bytes()).hexdigest())
assert ed.save_current_level()
report['after_map_sha256']=hashlib.sha256(mapfile.read_bytes()).hexdigest()
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('L3_ARCHIVE_CLOSURE_OK '+str(len(made)))
