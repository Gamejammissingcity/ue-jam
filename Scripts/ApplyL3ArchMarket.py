"""Reuse L2 props to dress the two existing Reality-only blockers. Never replace gameplay actors."""
import ast,hashlib,json,math,random,shutil
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchMarket';TAG='L3_ArchMarket'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
original=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in original),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in original}
def appearance(a):return [(c.get_name(),c.get_editor_property('visible'),c.get_editor_property('cast_shadow')) for c in a.get_components_by_class(u.StaticMeshComponent)]
visual_before={a.get_name():appearance(a) for a in original};(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3ArchMarket/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Backup differs'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
bylabel={a.get_actor_label():a for a in original};owners={name:bylabel[name] for name in ['BrokenArch','ClosedMarket']}
for a in owners.values():assert a.get_editor_property('world_filter')==0 and str(a.get_editor_property('requires_flag'))=='None'
base='/Game/Art/L2/Quaternius/Meshes/'
meshes={key:load(base+folder+'/'+name) for key,folder,name in [('brick','Village','SM_Prop_Brick1'),('stall','Props','SM_Stall_Empty'),('crate','Props','SM_Crate_Wooden'),('barrel','Props','SM_Barrel'),('farmcrate','Props','SM_FarmCrate_Empty'),('fence','Village','SM_Prop_WoodenFence_Single'),('frame','Village','SM_DoorFrame_Flat_WoodDark'),('support','Village','SM_Prop_Support'),('lantern','Props','SM_Lantern_Wall')]}
stone_mat=load('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');wood_mat=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber')
cloth=[load('/Game/Art/L2/BuildingStyle/Colors/MI_'+style+'_RoofTiles_Red') for style in ['Sage','Ivory','Ochre']]
made=[];records=[];rng=random.Random(20261104)
def add(owner,name,key,x,y,bottom,k=1,rotation=(0,0,0),material=None,canopy=None):
 source=owners[owner];p=source.get_actor_location();s=source.get_actor_scale3d()*100;mesh=meshes[key]
 a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(pitch=rotation[0],yaw=rotation[1],roll=rotation[2]));a.set_actor_label('L3ArchMarket_'+name);a.set_folder_path('L3/Art/ArchMarket/'+owner)
 c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);a.set_actor_enable_collision(False);a.tags=[u.Name(TAG),u.Name('Reality'),u.Name('NoCollision')]
 for slot in range(len(mesh.static_materials)):
  original_mat=mesh.get_material(slot);assert original_mat,(key,slot)
  mat=material or (canopy if canopy and 'banner' in original_mat.get_name().lower() else original_mat);c.set_material(slot,mat)
 a.set_actor_scale3d(u.Vector(k,k,k));o,e=a.get_actor_bounds(False)
 fit=min(1,(s.x-8)/(e.x*2),(s.y-8)/(e.y*2),(s.z-8)/(e.z*2));k*=fit
 a.set_actor_scale3d(u.Vector(k,k,k));o,e=a.get_actor_bounds(False);q=a.get_actor_location()
 cx=max(p.x-s.x/2+e.x+2,min(p.x+s.x/2-e.x-2,p.x+x));cy=max(p.y-s.y/2+e.y+2,min(p.y+s.y/2-e.y-2,p.y+y));z=max(p.z-s.z/2,min(p.z+s.z/2-e.z*2,p.z-s.z/2+bottom))
 a.set_actor_location(u.Vector(q.x+cx-o.x,q.y+cy-o.y,q.z+z-o.z+e.z),False,False)
 o,e=a.get_actor_bounds(False)
 assert abs(o.x-p.x)+e.x<=s.x/2+.01 and abs(o.y-p.y)+e.y<=s.y/2+.01
 assert o.z-e.z>=p.z-s.z/2-.01 and o.z+e.z<=p.z+s.z/2+.01
 made.append(a);records.append(dict(actor=a.get_actor_label(),owner=owner,mesh=mesh.get_path_name(),position=xyz(a.get_actor_location()),scale=k,rotation=list(rotation),within_blocker_bounds=True));return a

# Old arch: unequal masonry piers, incomplete arch stones and a substantial rubble seal.
brick=meshes['brick'].get_bounds().box_extent*2;k=3.7;bw,bdepth,bh=brick.x*k,brick.y*k,brick.z*k
for side,rows in [(-1,12),(1,10)]:
 for row in range(rows):
  for depth in range(4):
   add('BrokenArch','Pier_%d_%d_%d'%(side,row,depth),'brick',side*345+(6 if row%2 else -6),-142+depth*94,row*bh,k,material=stone_mat)
for index,degrees in enumerate([20,35,50,130,145,160]):
 theta=math.radians(degrees);x=300*math.cos(theta);z=610+300*math.sin(theta);pitch=math.degrees(math.atan2(-math.cos(theta),math.sin(theta)))
 for depth in [-105,0,105]:add('BrokenArch','ArchVoussoir_%d_%d'%(index,depth),'brick',x,depth,z-45,3.5,(pitch,0,0),stone_mat)
for row in range(6):
 for col in range(-2,3):
  if row>3 and abs(col)==2:continue
  for depth in [-110,20,140]:
   add('BrokenArch','Rubble_%d_%d_%d'%(row,col,depth),'brick',col*104+rng.uniform(-12,12),depth+rng.uniform(-9,9),row*70,3.2,(rng.uniform(-12,12),rng.uniform(-16,16),rng.uniform(-9,9)),stone_mat)
for i,x in enumerate([-190,0,190]):add('BrokenArch','FallenLintel_'+str(i),'brick',x,-5,440,5.0,(0,-4+i*4,12-i*10),stone_mat)
# Reused timber shoring makes the ruined passage read as deliberately closed.
for i,x in enumerate([-215,215]):add('BrokenArch','TimberBrace_'+str(i),'support',x,-175,105,1.45,(0,90,0),wood_mat)

# Closed market: six stalls with three canopy palettes, fenced fronts and stacked cargo.
for row,y in enumerate([-155,185]):
 for col,x in enumerate([-410,0,410]):
  add('ClosedMarket','Stall_%d_%d'%(row,col),'stall',x,y,0,1.78,(0,180 if row==0 else 0,0),canopy=cloth[(row+col)%3])
  add('ClosedMarket','EmptyTray_%d_%d'%(row,col),'farmcrate',x+20,y-55,108,1.4,(0,8*(col-1),0))
for col,x in enumerate([-470,-235,0,235,470]):
 levels=[3,2,3,2,3][col]
 for level in range(levels):add('ClosedMarket','Cargo_%d_%d'%(col,level),'crate',x+rng.uniform(-12,12),-340+rng.uniform(-8,8),level*132,1.45,(0,rng.uniform(-8,8),0))
for i,(x,y) in enumerate([(-520,60),(-270,340),(270,340),(520,60)]):
 add('ClosedMarket','Barrel_'+str(i),'barrel',x,y,0,1.5,(0,i*31,0))
 if i in [1,2]:add('ClosedMarket','BarrelTop_'+str(i),'barrel',x,y,134,1.35,(0,i*21,0))
for i,x in enumerate([-460,-230,0,230,460]):add('ClosedMarket','FrontFence_'+str(i),'fence',x,-425,0,1.14,(0,0,0),wood_mat)
for side in [-1,1]:
 for i,y in enumerate([-220,20,260]):add('ClosedMarket','SideFence_%d_%d'%(side,i),'fence',side*620,y,0,1.14,(0,90,0),wood_mat)
add('ClosedMarket','GateFrame','frame',0,-55,0,2.65,material=wood_mat)
for i,x in enumerate([-560,560]):add('ClosedMarket','ClosedSideBrace_'+str(i),'support',x,-240,145,1.6,(0,0 if i==0 else 180,0),wood_mat)
for i,x in enumerate([-320,320]):add('ClosedMarket','Lantern_'+str(i),'lantern',x,-240,310,1.0,(0,180,0))

for a in owners.values():a.get_component_by_class(u.StaticMeshComponent).set_visibility(False,False);a.get_component_by_class(u.StaticMeshComponent).set_cast_shadow(False)
assert all(sig(a)==before[a.get_name()] for a in original),'Original gameplay properties changed'
changed=[a.get_actor_label() for a in original if appearance(a)!=visual_before[a.get_name()]];assert set(changed)==set(owners),changed
assert all(not a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in made)
for tag,expected in [('L3_L2Environment',17034),('L3_FoundationRepair',2254)]:
 count=sum(c.get_instance_count() for a in original if a.actor_has_tag(tag) for c in a.get_components_by_class(u.InstancedStaticMeshComponent));assert count==expected,(tag,count)
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value for p,value in protected_maps.items())
assert ed.save_current_level()
report=dict(new_actors=len(made),arch_parts=sum(r['owner']=='BrokenArch' for r in records),market_parts=sum(r['owner']=='ClosedMarket' for r in records),source_commit='7c5c180',retired_visuals=list(owners),protected_original_actors=len(original),original_gameplay_unchanged=True,vegetation_instances=17034,foundation_instances=2254,protected_maps=protected_maps,actors=records)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_ARCH_MARKET_OK '+str(len(made)))
