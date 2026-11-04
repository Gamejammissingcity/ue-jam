"""Dense medieval street fronts around the L2 playable courtyard; visual-only."""
import unreal as u,json,math,random,re
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
backup=root/'Artifacts/L2_before_dense_buildings.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors());tag='L2DenseBuildings';data=json.loads((root/'Artifacts/L2-imported-assets.json').read_text())
# Replace the near-town placeholders, retain the outer skyline and all gameplay assets.
old=[a for a in actors if a.actor_has_tag('L2TownExtension') and re.match(r'L2Town_House\d\d_',a.get_actor_label()) and int(a.get_actor_label()[12:14])<22]
# Derive exact house footprints from the previous masses so street openings stay clear.
houses=[]
for a in old:
 if a.get_actor_label().endswith('_Base'):
  b,e=a.get_actor_bounds(False);yaw=a.get_actor_rotation().yaw
  houses.append((int(a.get_actor_label()[12:14]),b.x,b.y,yaw,2*(e.y if abs(yaw)%180>45 else e.x),2*(e.x if abs(yaw)%180>45 else e.y)))
layout=root/'SourceArt/L2/TownExtension/dense-building-layout.json'
if len(houses)==22:layout.write_text(json.dumps(houses,indent=2),encoding='utf8')
elif not houses and layout.exists():houses=json.loads(layout.read_text())
else:raise RuntimeError('Expected 22 source house footprints')
def sig(a):
 p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
 return ([round(v,3) for v in [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,s.x,s.y,s.z]],a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)])
remove=old+[a for a in actors if a.actor_has_tag(tag)]
protected={a.get_name():sig(a) for a in actors if a not in remove}
for a in remove:sub.destroy_actor(a)
created=[];rng=random.Random(1103);cube='/Engine/BasicShapes/Cube';town='/Game/Art/L2/Town/Materials/'
stone=town+'M_Town_StoneMass';wood=town+'M_Town_DarkTimber'
def add(name,key,pos,size,yaw=0,mat=None,pitch=0):
 path=data[key]['path'] if key in data else key;mesh=u.load_asset(path);assert mesh,key
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=pitch,yaw=yaw,roll=0));a.set_actor_label('L2Dense_'+name);a.set_folder_path('L2/EnvironmentExtension/DenseBuildings');a.tags=[u.Name(tag),u.Name('NoCollision')]
 c=a.static_mesh_component;c.set_static_mesh(mesh);e=mesh.get_bounds().box_extent;a.set_actor_scale3d(u.Vector(size[0]/max(2*e.x,.01),size[1]/max(2*e.y,.01),size[2]/max(2*e.z,.01)))
 b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-b,False,False)
 c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,u.load_asset(mat))
 created.append(a);return a
# New infill sits beyond the original play bounds, beside rather than across streets.
infill=[(-4800,-1700,90,480,660),(-6400,-1700,90,520,650),(-4900,2200,90,480,620),(-7800,3200,0,540,650),(-7800,-1800,90,520,650),(4400,2200,-90,480,650),(4400,-1800,-90,500,620),(6800,2600,-90,540,650),(6800,-1700,-90,500,650),(-8200,-3100,180,540,700)]
for i,(x,y,yaw,w,d) in enumerate(infill):houses.append((22+i,x,y,yaw,w,d))
counts={}
for hi,cx,cy,yaw,w,d in sorted(houses):
 kind=['balcony','merchant','narrow','tower'][hi%4];counts[kind]=counts.get(kind,0)+1
 h=[1080,830,1250,1580][hi%4]+(hi%3)*70;levels=4 if kind=='tower' else 3 if kind in ['balcony','narrow'] else 2
 if kind=='tower':w=min(w,620);d=min(d,700)
 rad=math.radians(yaw);co=math.cos(rad);si=math.sin(rad)
 def p(x,y,z):return (cx+x*co-y*si,cy+x*si+y*co,z-40)
 def part(label,key,xyz,size,mat=None,extra=0,pitch=0):return add('%02d_%s'%(hi,label),key,p(*xyz),size,yaw+extra,mat,pitch)
 part('StoneBase',cube,(0,0,170),(w,d,340),stone)
 part('UpperMass',cube,(0,0,(h+340)/2),(w,d,h-340),town+'M_Town_Plaster'+str(hi%4))
 # Stone texture panels at ground floor on all four sides; no blank side walls.
 for face in range(4):
  fw,fd=(w,d) if face%2==0 else (d,w)
  angle=math.radians(face*90);cc=math.cos(angle);ss=math.sin(angle)
  def fp(x,y,z):return (x*cc-y*ss,x*ss+y*cc,z)
  n=max(2,round(fw/220))
  for j in range(n):
   xx=-fw/2+(j+.5)*fw/n
   part('Stone_%d_%d'%(face,j),'/Game/Art/L2/Town/Meshes/SM_Wall_UnevenBrick_Straight',fp(xx,-fd/2-4,170),(fw/n+2,25,340),extra=face*90)
  for level in range(levels):
   zz=170 if level==0 else 340+(h-340)*(level-.5)/(levels-1)
   for j in range(2 if fw>650 else 1):
    xx=(-.24*fw if j==0 else .24*fw) if fw>650 else 0
    if face==0 and level==0:continue
    part('Window_%d_%d_%d'%(face,level,j),'/Game/Art/L2/Town/Meshes/SM_Window_Wide_Flat1',fp(xx,-fd/2-25,zz),(100,25,145),extra=face*90)
  for level in range(1,levels):
   zz=340+(h-340)*(level-1)/(levels-1)
   part('Belt%d_%d'%(face,level),cube,fp(0,-fd/2-20,zz),(fw+26,24,26),wood,face*90)
  for xx in [-fw/2+12,fw/2-12]:part('Upright%d_%d'%(face,int(xx)),cube,fp(xx,-fd/2-20,h/2),(26,26,h),wood,face*90)
 part('Door','Door_1_Flat',(0,-d/2-28,110),(110,28,220))
 part('DoorFrame','DoorFrame_Flat_WoodDark',(0,-d/2-35,117),(140,36,245))
 roofheight=400 if kind!='tower' else 540
 part('Roof','Roof_RoundTiles_6x8',(0,0,h+roofheight/2),(w+110,d+110,roofheight))
 # Tall masonry chimney and roof window break repeated silhouettes.
 part('Chimney',cube,(w*.28,d*.15,h+roofheight*.65),(85,85,330),stone)
 part('ChimneyCap',cube,(w*.28,d*.15,h+roofheight*.65+170),(110,110,28),stone)
 part('Dormer','Roof_Front_Brick6',(0,-d*.20,h+100),(w*.42,120,220))
 if kind=='balcony':
  part('Balcony','Balcony_Simple_Straight',(0,-d/2-115,540),(w*.86,230,140))
  for xx in [-w*.32,w*.32]:part('BalconySupport','Prop_Support',(xx,-d/2-75,405),(55,130,220))
 elif kind=='merchant':
  part('ShopCanopy','Roof_RoundTiles_6x8',(0,-d/2-155,285),(w*.92,310,110))
  for xx in [-w*.4,w*.4]:part('ShopPost',cube,(xx,-d/2-250,125),(20,20,250),wood)
  part('ShopCounter','Stall_Empty',(0,-d/2-145,65),(w*.65,140,130))
  part('Stock','Barrel',(w*.32,-d/2-240,58),(80,80,116))
 elif kind=='narrow':
  part('UpperBalcony','Balcony_Simple_Straight',(0,-d/2-65,h*.67),(w*.65,130,125))
 else:
  for xx in [-w*.32,w*.32]:part('TowerCornice',cube,(xx,-d/2-25,h-70),(70,60,130),stone)
 if hi%3==0:
  part('Vines','Prop_Vine1',(-w*.34,-d/2-40,h*.58),(130,35,h*.58))
for a in sub.get_all_level_actors():
 if a.get_name() in protected:assert sig(a)==protected[a.get_name()],a.get_actor_label()
assert all(not a.get_actor_enable_collision() for a in created)
assert ls.save_current_level()
report=dict(replaced_near_houses=22,added_infill_houses=len(infill),total_detailed_houses=len(houses),building_types=counts,new_mesh_actors=len(created),preserved_actor_count=len(protected),original_gameplay_and_sky_unchanged=True,new_buildings_collision=False)
(root/'Artifacts/L2-dense-buildings-report.json').write_text(json.dumps(report,indent=2),encoding='utf8');u.log('L2_DENSE_BUILDINGS_OK '+str(report))

