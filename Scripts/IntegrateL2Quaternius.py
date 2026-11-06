import unreal as u,json,math
from pathlib import Path
root=Path(u.Paths.project_dir());ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
data=json.loads((root/'Artifacts/L2-imported-assets.json').read_text())
original=list(sub.get_all_level_actors());by={}
for a in original:by.setdefault(a.get_actor_label(),[]).append(a)
# Reruns update only this authoring pass.
for a in original:
 if a.actor_has_tag('L2Art20261102'):sub.destroy_actor(a)
original=[a for a in sub.get_all_level_actors()]
def _pose(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
 return tuple(round(v,4) for v in [p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z])
baseline={}
for a in original:
 if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.WML2CloudDirector,u.WMDirector)):
  baseline[a.get_name()]=_pose(a)
assets=u.AssetToolsHelpers.get_asset_tools()
def solid(name,color,metal=0,rough=.95):
 p='/Game/Art/L2/Materials/'+name
 m=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else assets.create_asset(name,'/Game/Art/L2/Materials',u.Material,u.MaterialFactoryNew())
 if not u.MaterialEditingLibrary.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR):
  e=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant3Vector);e.constant=u.LinearColor(*color,1);u.MaterialEditingLibrary.connect_material_property(e,'',u.MaterialProperty.MP_BASE_COLOR)
  for prop,value in [(u.MaterialProperty.MP_ROUGHNESS,rough),(u.MaterialProperty.MP_METALLIC,metal)]:
   c=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant);c.r=value;u.MaterialEditingLibrary.connect_material_property(c,'',prop)
  u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m)
 return m
wood=solid('M_L2_WarmWood',(.28,.13,.045));stone=solid('M_L2_WellStone',(.30,.34,.27));water=solid('M_L2_WellWater',(.035,.21,.28),.65,.12);iron=solid('M_L2_Iron',(.10,.13,.12),.35,.65)
def add(name,mesh,pos,size=None,yaw=0,collision=False,world=None,mat=None):
 m=u.load_asset(data[mesh]['path']) if mesh in data else u.load_asset(mesh)
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label('L2Art_'+name);a.set_folder_path('L2/Art/'+('Interior' if 'Interior' in name else 'Environment'))
 c=a.static_mesh_component;c.set_static_mesh(m)
 if size:
  b=m.get_bounds();ex=b.box_extent;a.set_actor_scale3d(u.Vector(size[0]/max(ex.x*2,.01),size[1]/max(ex.y*2,.01),size[2]/max(ex.z*2,.01)))
 # Place desired bounding-box center in world coordinates, robust to exported origins.
 b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*pos)-b,False,False)
 tags=['L2Art20261102']+([] if collision else ['NoCollision'])+([] if world is None else [world])
 a.tags=[u.Name(t) for t in tags]
 a.set_actor_enable_collision(collision);c.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
 if collision:
  m.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);u.EditorAssetLibrary.save_loaded_asset(m)
 if mat:
  for i in range(m.get_num_sections(0)):c.set_material(i,mat)
 return a
def hide(label,disable=False):
 for a in by.get(label,[]):
  if isinstance(a,u.StaticMeshActor):a.static_mesh_component.set_visibility(False)
  if disable:a.set_actor_enable_collision(False);a.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
# Existing courtyard, attic, well rims remain exact gameplay collision proxies.
hide('Pharmacy',True)
for n in ['AtticFloor','AtticWall','WellBase','WellRim']:hide(n)
# Building footprint: original pharmacy plus attic; open western entrance, no wall across clue landing.
for x in range(300,1700,200):
 for y in range(-800,1200,200):add('PharmacyFloor','Floor_WoodDark',(x,y,0),(200,200,4),collision=True)
for y in range(-800,1200,200):
 add('EastWall','Wall_Plaster_Window_Wide_Flat' if y%600==0 else 'Wall_Plaster_Straight',(1760,y,270),(200,35,540),90,True)
for x in range(300,1700,200):
 add('SouthWall','Wall_Plaster_Straight',(x,-920,270),(200,35,540),0,True)
 add('NorthWall','Wall_Plaster_Straight',(x,1220,270),(200,35,540),0,True)
for y in [-800,-600,0,200,1000,1200]:
 add('WestWall','Wall_Plaster_Straight',(190,y,270),(200,35,540),90,True)
for y in [-800,-600,-400,-200,0,200,400,1200]:
 add('UpperWest','Wall_Plaster_Window_Wide_Flat',(190,y,700),(200,35,320),90,True)
for x in range(300,1700,200):
 add('UpperSouth','Wall_Plaster_Straight',(x,-920,700),(200,35,320),0,True)
# Upper room exterior leaves the branch's landing side open.
for x in range(300,1700,200):
 add('UpperNorth','Wall_Plaster_Window_Wide_Flat',(x,1220,700),(200,35,320),0,True)
for y in range(-800,1200,200):
 add('UpperEast','Wall_Plaster_Straight',(1760,y,700),(200,35,320),90,True)
for x in range(300,1700,200):
 for y in range(200,1200,200):add('AtticDeck','Floor_WoodDark',(x,y,538),(200,200,4),collision=True)
add('Roof','Roof_RoundTiles_6x8',(975,130,1120),(1760,2440,520),0,False)
# Reality-only stairs allow exploration without granting a shortcut through the memory ability course.
add('StairsLower','Stair_Interior_Simple',(1430,-540,150),(170,460,300),0,True,'Reality')
add('StairsUpper','Stair_Interior_Simple',(1430,-80,420),(170,460,240),0,True,'Reality')
# Furnish walls, keep branch spawn, mirror, cloud-entry and attic safe points clear.
for x,y in [(1600,750),(1600,150),(1600,-650)]:
 add('Interior_Cabinet','Cabinet',(x,y,95),(150,65,190),90)
add('Interior_Counter','Workbench_Drawers',(600,-650,55),(240,90,110))
for i,n in enumerate(['Potion_1','Potion_2','Potion_4','Bottle_1']):
 add('Interior_Potion',n,(510+i*55,-650,130),(28,28,38))
add('Interior_Bookcase','Bookcase_2',(1500,1080,650),(180,60,220),180)
add('Interior_ClueDesk','Table_Large',(430,930,585),(170,90,90))
add('Interior_DeliveryRecord','Scroll_1',(430,910,640),(60,40,8))
add('Interior_Books','Book_Stack_1',(500,950,650),(45,35,30))
add('Interior_Chair','Chair_1',(440,1080,585),(60,60,90))
for x,y in [(-1700,-600),(-1700,-200),(-1700,1450)]:
 add('Crate','Crate_Wooden',(x,y,55),(110,110,110),collision=True)
add('CourtyardStall','Stall_Empty',(-1650,-1150,145),(280,170,290))
add('CourtyardBench','Bench',(-1050,-1250,40),(180,65,80))
add('CourtyardBarrel','Barrel',(-1750,1250,70),(110,110,140),collision=True)
add('WellBucket','Bucket_Wooden_1',(-1500,1000,40),(65,65,80))
add('WellRope','Rope_2',(-1480,1060,85),(80,70,12))
for idx,a in enumerate(by.get('WellRim',[])):
 p=a.get_actor_location();_,e=a.get_actor_bounds(False)
 add('WellMasonry'+str(idx),'Prop_Brick1',(p.x,p.y,p.z),(e.x*2,e.y*2,e.z*2),mat=stone)
for a in by.get('WellWater',[]):a.static_mesh_component.set_material(0,water)
# Custom mechanism only where the free kit has no lever: reuse a timber support and simple grip.
add('LeverPedestal','Prop_Support',(-650,550,48),(70,70,96),mat=wood)
handle=add('LeverHandle','/Engine/BasicShapes/Cube',(-650,550,105),(12,12,100),mat=iron,world='Reality')
handle.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
handle.tags=list(handle.tags)+[u.Name('L2LeverHandle')]
# Place the decorative handle at the existing interaction node.
handle.set_actor_location(u.Vector(-650,550,115),False,False)

grip=add('LeverGrip','/Engine/BasicShapes/Sphere',(-650,550,155),(26,26,26),mat=wood,world='Reality')
grip.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
grip.attach_to_actor(handle,'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False)
for a in by.get('Courtyard',[]):a.static_mesh_component.set_material(0,u.load_asset('/Game/Art/L2/Ground/M_L2_StoneRoad') or stone)
for i,pos in enumerate([(750,-300,250),(1100,800,770)]):
 a=sub.spawn_actor_from_class(u.PointLight,u.Vector(*pos));a.set_actor_label('L2Art_InteriorFill'+str(i));a.set_folder_path('L2/Art/Interior');a.tags=[u.Name('L2Art20261102'),u.Name('NoCollision')]
 c=a.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(100000);c.set_attenuation_radius(1250);c.set_light_color(u.LinearColor(1,.83,.61,1));c.set_cast_shadows(False)
# Restore clear readouts at gameplay nodes; never hide or rename them.
for a in sub.get_all_level_actors():
 if a.get_name() in baseline:assert _pose(a)==baseline[a.get_name()],a.get_actor_label()
# Inspect import slots: every selected mesh has assigned materials.
for rec in data.values():
 m=u.load_asset(rec['path'])
 assert all(s.material_interface for s in m.static_materials),rec['path']
assert ls.save_current_level()
report=dict(baseline='8db629d3390e3ccf1c9187900e7737e085a81aa4',preserved_gameplay_actors=len(baseline),art_actors=sum(a.actor_has_tag('L2Art20261102') for a in sub.get_all_level_actors()),models=len(data),map='/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
(root/'Artifacts/L2-art-integration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('L2_ART_INTEGRATION_OK '+str(report))
