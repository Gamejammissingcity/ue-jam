"""Reuse archive interior cosmetics; preserve every existing gameplay/collision property."""
import ast,json,math,hashlib,shutil,re
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/ArchiveInterior';TAG='L3_ArchiveInterior'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
original=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in original),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
def fullsig(a):
 d=sig(a)
 for p in ['text','display_name','enabled','arrival_third','recovery_point','lifetime','destination_world','arrival_yaw','cp_index','requires_flag','sets_flag']:
  try:d[p]=str(a.get_editor_property(p))
  except Exception:pass
 if isinstance(a,u.TextRenderActor):d['sign_text']=str(a.text_render.get_editor_property('text'))
 d['components']=[]
 for c in a.get_components_by_class(u.PrimitiveComponent):
  entry=dict(name=c.get_name(),class_name=c.get_class().get_name(),collision=str(c.get_collision_enabled()),profile=str(c.get_collision_profile_name()),overlap=c.get_editor_property('generate_overlap_events'),relative_location=xyz(c.get_editor_property('relative_location')),relative_scale=xyz(c.get_editor_property('relative_scale3d')))
  entry['responses']=[str(c.get_collision_response_to_channel(getattr(u.CollisionChannel,n))) for n in ['ECC_PAWN','ECC_VISIBILITY','ECC_CAMERA']] if hasattr(u.CollisionChannel,'ECC_PAWN') else [str(c.get_collision_response_to_channel(n)) for n in [u.CollisionChannel.PAWN,u.CollisionChannel.VISIBILITY,u.CollisionChannel.CAMERA]]
  d['components'].append(entry)
 return d
def norm(d):
 if isinstance(d,dict) and 'components' in d:
  d=dict(d)
  d['components']=sorted([c for c in d['components'] if c.get('class_name') not in ('BillboardComponent','ArrowComponent')],key=lambda c:c['name'])
 return re.sub(r'0x[0-9a-fA-F]+','ADDRESS',json.dumps(d,sort_keys=True))

before={a.get_name():fullsig(a) for a in original};(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf-8')
bylabel={a.get_actor_label():a for a in original}
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3ArchiveInterior/Before/L3_MemoryMaze.umap'
backup.parent.mkdir(parents=True,exist_ok=True);assert not backup.exists(),'Backup exists';shutil.copy2(mapfile,backup)
othermaps={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
paths=dict(frame='/Game/Art/L2/Quaternius/Meshes/Village/SM_DoorFrame_Flat_WoodDark',moon='/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicMoonRune',water='/Game/Art/L2/MechanismSamples/Meshes/SM_CeramicWaterRune',compass='/Game/Art/L2/RemainingProps/Meshes/SM_CloudCheckpointCompass',stone='/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone',post='/Game/Art/L1/Supplement/Meshes/Addition/SM_L1Supp_1_001',floor='/Game/Art/L2/Quaternius/Meshes/Village/SM_Floor_WoodDark',potion1='/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_1',potion2='/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_2',potion4='/Game/Art/L2/Quaternius/Meshes/Props/SM_Potion_4')
meshes={k:load(p) for k,p in paths.items()}
mats={}
for slot,name in [('Ceramic','DustyLavenderCeramic'),('Copper','AgedCopper'),('Petal','CreamGoldInlay'),('Glass','FrostedMint'),('Light','WarmLampCore')]:
 mats[slot]=load('/Game/Art/L2/MechanismSamples/M_'+name)
for slot,name in [('Stone','WeatheredCreamStone'),('Rune','GentleRune')]:mats[slot]=load('/Game/Art/L2/RemainingProps/M_'+name)
wood=load('/Game/Art/L2/BuildingStyle/Colors/MI_Ivory_Wood_Light');darkwood=load('/Game/Art/L1/Materials/StructureRepair/MI_Timber')
purple=load('/Game/Art/L2/PotionTargets/M_MemoryPotion');rivermat=load('/Game/WaterMirrorTown/L2Cloud/Materials/MI_Mirror')
made=[];records=[];hidden=[];hidden_text=[]
def retire(a):
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if c.get_editor_property('visible'):c.set_visibility(False,False);c.set_cast_shadow(False)
 hidden.append(a.get_actor_label())
def add(name,key,center,bottom,fit=None,size=None,yaw=0,roll=0,override=None):
 m=meshes[key];a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw,roll=roll))
 a.set_actor_label('L3ArchiveInterior_'+name);a.set_folder_path('L3/Art/ArchiveInterior');a.tags=[u.Name(TAG),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False)
 c=a.static_mesh_component;c.set_static_mesh(m);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i,slot in enumerate(m.static_materials):
  slotname=str(slot.material_slot_name)
  material=override or mats.get(slotname)
  if material is None:
   material=wood if key in ['frame','post','floor'] else m.get_material(i)
  assert material and 'WorldGridMaterial' not in material.get_path_name(),(name,slotname)
  c.set_material(i,material)
 b=m.get_bounds().box_extent*2
 if size:a.set_actor_scale3d(u.Vector(size[0]/b.x,size[1]/b.y,size[2]/b.z))
 else:
  f=fit or (b.x,b.y,b.z);k=min(f[0]/b.x,f[1]/b.y,f[2]/b.z);a.set_actor_scale3d(u.Vector(k,k,k))
 o,e=a.get_actor_bounds(False);p=a.get_actor_location()
 a.set_actor_location(u.Vector(p.x+center[0]-o.x,p.y+center[1]-o.y,p.z+bottom-o.z+e.z),False,False)
 made.append(a);records.append(dict(label=a.get_actor_label(),mesh=m.get_path_name(),position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d())));return a
def text(name,value,p,size=24):
 a=scene.spawn_actor_from_class(u.TextRenderActor,u.Vector(*p),u.Rotator(yaw=-90))
 a.set_actor_label('L3ArchiveInterior_Text_'+name);a.set_folder_path('L3/Art/ArchiveInterior/Labels');a.tags=[u.Name(TAG),u.Name('Memory'),u.Name('NoCollision')];a.set_actor_enable_collision(False)
 c=a.text_render;c.set_text(value);c.set_world_size(size);c.set_text_render_color(u.Color(244,231,195,255));made.append(a);return a
def plaque(name,value,center,width=250,height=65,size=23,post=False):
 x,y,z=center
 # Source floor XY panel becomes a vertical XZ timber board.
 add(name+'_Board','floor',(x,y),z-height/2,size=(width,height,12),roll=90,override=darkwood)
 if post:add(name+'_Post','post',(x,y+10),2200,size=(22,24,z-2200-20),override=wood)
 text(name,value,(x+width/2-12,y-9,z-10),size)
inventory=json.loads((OUT/'inventory-before.json').read_text())
# Retire debug labels and blue signboard/post blocks, retaining the actual evidence text in nodes.
for row in inventory:
 if row['type']=='TextRenderActor':
  a=bylabel[row['label']];a.text_render.set_visibility(False,False);hidden_text.append(a.get_actor_label())
  for prefix in ['L3Art_SignBoard_','L3Art_SignPost_']:
   label=prefix+row['name']
   if label in bylabel:retire(bylabel[label])
for row in inventory:
 label=row['label']
 if label.startswith('Marker_'):retire(bylabel[label])
# Existing evidence furniture remains; replace debug names with modest desk labels.
for name,value,x in [('EvidenceL1','OLD BRIDGE RECORD',21700),('EvidenceL2','DELIVERY RECORD',22300)]:
 plaque(name,value,(x,4080,2280),240,44,18)
plaque('ArchiveMap','ARCHIVE MAP',(22000,4680,2320),230,48,20)
# Choice signs remain at the original three interaction positions and never mark a preferred answer.
for name,value,x,y in [('ChoiceWest','WEST / OLD SHOP',21000,4460),('ChoiceEast','EAST / NEW SHOP',23000,4460),('ChoiceMarket','MARKET',22000,3660)]:
 for suffix in ['Post','Board','Arrow']:retire(bylabel['L3Art_'+name+'_'+suffix])
 plaque(name,value,(x,y,2400),250,65,22,True)
# The displayed map clue is copied without changing its content or original evidence node.
clue=next(r for r in inventory if r.get('text','').startswith('WEST: OLD SHOP'))
plaque('MapLegend',clue['text'],(22000,5235,2500),670,60,21)
plaque('RoomTitle','TOWN ARCHIVE',(22000,5265,2820),450,75,28)
# Ground checkpoint uses an existing compass badge.
for a in original:
 if a.get_actor_label().startswith('L3Art_CP8_'):retire(a)
add('CheckpointCompass','compass',(22000,4200),2202,fit=(180,180,20))
# Both mirrors retain their water surface; specialised water/transfer effects are TA work.
for name,x,y,title in [('ArchiveReturn',23200,4200,'RETURN'),('M9',22600,3800,'FINAL COURT')]:
 for a in original:
  label=a.get_actor_label()
  if label.startswith('L3Art_'+name+'_') and not label.endswith('_Water'):retire(a)
 add(name+'_Frame','frame',(x,y),2200,fit=(325,100,400))
 for i in range(12):
  angle=2*math.pi*i/12
  add(name+'_Rim_'+str(i),'stone',(x+110*math.cos(angle),y+110*math.sin(angle)),2200,size=(27,65,30),yaw=angle*180/math.pi)
 add(name+'_Rune','water',(x,y-32),2630,fit=(30,94,147),yaw=-90)
 plaque(name,title,(x,y-30,2580),205,45,20)
# Purple bottles and ceramic emblems replace target spheres; hidden spheres remain the only raycast targets.
for name,key,x,y in [('FinalWest','potion1',21000,4700),('FinalEast','potion2',23000,4700),('FinalMarket','potion4',22000,3200)]:
 retire(bylabel[name])
 for a in original:
  if a.get_actor_label().startswith('L3Art_'+name+'_'):retire(a)
 add(name+'_Pedestal','post',(x,y),2200,size=(85,85,190),override=darkwood)
 add(name+'_Cap','floor',(x,y),2384,size=(150,150,12),override=wood)
 add(name+'_Vessel',key,(x,y),2395,fit=(130,130,130),override=purple)
 add(name+'_Emblem','moon',(x,y+85),2420,fit=(28,90,140),yaw=-90)
 plaque(name,name.replace('Final','').upper()+' ANCHOR',(x,y+90,2590),235,55,21)
# Replace the map river basic cube with an existing thin module, preserving dimensions and the clue layout.
retire(bylabel['L3Archive_MapRiver'])
add('MapCanal','floor',(22000,5000),2272.5,size=(90,600,15),override=rivermat)
changed=[a.get_actor_label() for a in original if norm(fullsig(a))!=norm(before[a.get_name()])]
assert not changed,changed[:20]
assert all(not a.get_actor_enable_collision() for a in made)
assert all(a.static_mesh_component.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION for a in made if isinstance(a,u.StaticMeshActor))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in othermaps.items())
assert ed.save_current_level()
report=dict(original_actors=len(original),new_actors=len(made),hidden_visuals=sorted(set(hidden)),hidden_debug_text=hidden_text,unchanged_gameplay=True,unchanged_collision=True,evidence_text_unchanged=True,targets=['FinalWest','FinalEast','FinalMarket'],remaining_ta_water=['L3Art_ArchiveReturn_Water','L3Art_M9_Water'],retained_finished_ground='L3L2_Surface_F1_Archive',actors=records,before_map_sha256=hashlib.sha256(backup.read_bytes()).hexdigest(),after_map_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest())
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('ARCHIVE_INTERIOR_APPLY_OK '+str(len(made)))
