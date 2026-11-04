"""Repair pharmacy dressing and reality stairs without changing L2 progression or cloud route."""
import unreal as u,json,math,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
backup=R/'Artifacts/L2_before_interior_repair.umap'
if not backup.exists():shutil.copy2(R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',backup)
actors=list(sub.get_all_level_actors());data=json.loads((R/'Artifacts/L2-imported-assets.json').read_text())
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [round(v,4) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]]
protected={a.get_name():sig(a) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector))}
for a in actors:
 if a.actor_has_tag('L2InteriorRepair'):sub.destroy_actor(a)
removed=[]
for a in list(sub.get_all_level_actors()):
 label=a.get_actor_label();p,e=a.get_actor_bounds(False)
 if label in ['L2Art_StairsLower','L2Art_StairsUpper'] or (label.startswith('L2Soft_') and 215<p.x<1735 and -895<p.y<1195):
  removed.append(label);sub.destroy_actor(a)
actors=list(sub.get_all_level_actors())
def find(label):return next(a for a in actors if a.get_actor_label()==label)
def center(a,pos):
 p,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-p,False,False)
def tags(a,world=None,collision=False):
 a.tags=[u.Name(t) for t in ['L2InteriorRepair']+([world] if world else [])+([] if collision else ['NoCollision'])]
 a.set_folder_path('L2/Art/InteriorRepair')
wood=u.load_asset('/Game/Art/L2/Materials/M_L2_WarmWood');dark=u.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_DarkWood')
created=[]
def add(name,key,pos,size,yaw=0,collision=False,world=None,mat=None):
 mesh=u.load_asset(data[key]['path'] if key in data else key);assert mesh,key
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label('L2Interior_'+name);c=a.static_mesh_component;c.set_static_mesh(mesh)
 b=mesh.get_bounds();a.set_actor_scale3d(u.Vector(*[size[i]/max([b.box_extent.x,b.box_extent.y,b.box_extent.z][i]*2,.001) for i in range(3)]));center(a,pos)
 if mat:
  for i in range(len(c.get_materials())):c.set_material(i,mat)
 c.set_collision_profile_name('BlockAll' if collision else 'NoCollision');a.set_actor_enable_collision(collision);tags(a,world,collision);created.append(a);return a
def box(name,pos,size,collision=False,world=None,mat=None):return add(name,'/Engine/BasicShapes/Cube',pos,size,collision=collision,world=world,mat=mat or wood)
# 20 cm risers, 32 cm treads, continuous to the existing 540 cm attic deck.
for i in range(27):
 top=(i+1)*20;box('Stair%02d'%i,(1430,-770+(i+.5)*32,top/2),(180,32.2,top),True,'Reality')
 # Outer balusters and horizontal handrail segments do not narrow the 180 cm walking width.
 if i%3==0:box('StairPost%02d'%i,(1533,-770+(i+.5)*32,top+48),(9,9,96),True,'Reality',dark)
 rail=box('StairRail%02d'%i,(1533,-770+(i+.5)*32,top+98),(10,39,9),True,'Reality',dark);rail.set_actor_rotation(u.Rotator(pitch=0,yaw=0,roll=math.degrees(math.atan2(20,32))),False)
box('Landing',(1430,112,532),(180,40,16),True,'Reality')
# Guard the open attic edge while leaving the stair head clear.
for x,w in [(800,1120),(1640,180)]:
 box('AtticRail',(x,95,635),(w,10,12),True,'Reality',dark)
 for xx in [x-w/2,x,x+w/2]:box('AtticPost',(xx,95,585),(10,10,96),True,'Reality',dark)
# Align the visible archive with the actual clue interaction, and rest books on the desk.
center(find('L2Art_Interior_ClueDesk'),(430,780,585))
center(find('L2Art_Interior_DeliveryRecord'),(430,750,634))
center(find('L2Art_Interior_Books'),(485,790,645))
center(find('L2Art_Interior_Chair'),(430,920,585))
for name in ['L2Art_Interior_ClueDesk','L2Art_Interior_DeliveryRecord','L2Art_Interior_Books','L2Art_Interior_Chair']:
 a=find(name);a.tags=list(a.tags)+[u.Name('Memory')]
# A solid roof is appropriate in reality; the memory course approaches from above.
roof=find('L2Art_Roof');roof.tags=[t for t in roof.tags if str(t)!='Memory']+[u.Name('Reality')]
# Service area stays south of the entrance-to-stair circulation route.
center(find('L2Art_Interior_Counter'),(650,-450,55))
for i,a in enumerate([a for a in actors if a.get_actor_label()=='L2Art_Interior_Potion']):center(a,(560+i*55,-450,129))
add('DispensaryBack','Bookcase_2',(650,-830,140),(430,60,280),180)
add('DispensarySide','Cabinet',(330,-580,95),(150,65,190),90)
add('PreparationTable','Table_Large',(1060,-550,48),(170,90,96))
for i in range(4):add('PreparationBottle'+str(i),['Potion_1','Potion_2','Bottle_1','Potion_4'][i],(1010+i*32,-550,116),(22,22,40))
add('StockCrate','Crate_Wooden',(350,-780,42),(80,80,84))
add('StockBarrel','Barrel',(1060,-800,55),(85,85,110))
add('WaitingBench','Bench',(350,1040,40),(180,65,80),90)
add('NorthCabinet','Cabinet',(1130,1110,95),(220,65,190))
for i in range(6):add('BackStock'+str(i),'Potion_2' if i%2 else 'Bottle_1',(485+i*64,-825,304),(25,25,44))
# Warm high output fill matches the scene's daylight exposure, with no exterior light changes.
for a in actors:
 if a.get_actor_label().startswith('L2Art_InteriorFill'):a.point_light_component.set_intensity(650000);a.point_light_component.set_attenuation_radius(1450)
for i,(pos,power) in enumerate([((700,-350,440),1400000),((1100,800,830),900000)]):
 a=sub.spawn_actor_from_class(u.PointLight,u.Vector(*pos));a.set_actor_label('L2Interior_WarmFill'+str(i));tags(a);c=a.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(power);c.set_attenuation_radius(1500);c.set_light_color(u.LinearColor(1,.85,.65,1));c.set_cast_shadows(False)
# Existing gameplay remains exact: node positions, prerequisites and route are untouched.
assert {a.get_name():sig(a) for a in sub.get_all_level_actors() if a.get_name() in protected}==protected
assert ls.save_current_level()
report=dict(removed=removed,created=len(created),stair_rise_cm=20,stair_tread_cm=32,stair_width_cm=180,stair_top_cm=540,protected=protected,clue_visual_center=[430,750,634],backup=str(backup))
(R/'Artifacts/l2-interior-repair.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('L2_INTERIOR_REPAIR_OK '+str(len(created)))
