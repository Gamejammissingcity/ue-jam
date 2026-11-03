"""Extend L2 scenery, preserve gameplay, reproduce L1 art branch dff78b5 sky recipe."""
import unreal as u,json,math,random
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'SourceArt/L2/TownExtension';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
u.log('ROTATOR_POSITIONAL_CHECK '+str(u.Rotator(0,90,0)))
tag='L2TownExtension';allactors=list(sub.get_all_level_actors())
for a in allactors:
 if a.actor_has_tag(tag):sub.destroy_actor(a)
original=list(sub.get_all_level_actors())
def pose(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
 return [round(v,4) for v in [p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z]]
protected={a.get_name():(pose(a),a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)]) for a in original if isinstance(a,(u.StaticMeshActor,u.WMNode,u.WML2CloudPiece,u.WMDirector,u.WML2CloudDirector,u.PlayerStart))}
tools=u.AssetToolsHelpers.get_asset_tools();base='/Game/Art/L2/Town'
meshes=json.loads((root/'Artifacts/L2-imported-assets.json').read_text())
def asset(path,dest,name,fbx=False):
 if u.EditorAssetLibrary.does_asset_exist(dest+'/'+name):return u.load_asset(dest+'/'+name)
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=dest;t.destination_name=name;t.automated=True;t.save=True
 if fbx:
  o=u.FbxImportUI();o.import_mesh=True;o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o
 tools.import_asset_tasks([t]);assert t.imported_object_paths,str(path)
 return u.load_asset(t.imported_object_paths[0])
def material(name,color):
 p=base+'/Materials/'+name
 m=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else tools.create_asset(name,base+'/Materials',u.Material,u.MaterialFactoryNew())
 if not u.MaterialEditingLibrary.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR):
  c=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.constant=u.LinearColor(*color,1);assert u.MaterialEditingLibrary.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
  r=u.MaterialEditingLibrary.create_material_expression(m,u.MaterialExpressionConstant);r.r=.95;assert u.MaterialEditingLibrary.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
  u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m)
 return m
terrain=material('M_Town_Meadow',(.13,.19,.075));darkwood=material('M_Town_DarkTimber',(.11,.055,.022));stone=material('M_Town_StoneMass',(.32,.34,.30))
plasters=[material('M_Town_Plaster'+str(i),c) for i,c in enumerate([(.54,.43,.29),(.41,.40,.31),(.57,.51,.38),(.38,.43,.39)])]
mountmats=[material('M_Town_Mountain'+str(i),c) for i,c in enumerate([(.12,.19,.21),(.17,.23,.25),(.22,.28,.30),(.25,.30,.33)])]
# Source-authored modular stone wall and windows; preserve their trim/material slots.
village=root/'SourceArt/Quaternius/L2MegaKits/medieval-village-megakit/Medieval Village MegaKit[Standard]'
for name in ['Wall_UnevenBrick_Straight','Window_Wide_Flat1','WindowShutters_Wide_Flat_Open','Prop_MetalFence_Simple']:
 g=json.loads((village/'glTF'/(name+'.gltf')).read_text());m=asset(village/'FBX'/(name+'.fbx'),base+'/Meshes','SM_'+name,True)
 for i,slot in enumerate(m.static_materials):
  sn=str(slot.material_slot_name);mp='/Game/Art/L2/Quaternius/Materials/M_Village_'+sn
  mat=u.load_asset(mp) if u.EditorAssetLibrary.does_asset_exist(mp) else None
  if not mat:
   info=next((x for x in g.get('materials',[]) if x['name']==sn),None)
   texinfo=info.get('pbrMetallicRoughness',{}).get('baseColorTexture') if info else None
   if texinfo is not None:
    image=g['images'][g['textures'][texinfo['index']]['source']]['uri'];tex=asset(village/'glTF'/image,base+'/Textures',Path(image).stem)
    mat=tools.create_asset('M_Town_'+sn,base+'/Materials',u.Material,u.MaterialFactoryNew()) if not u.EditorAssetLibrary.does_asset_exist(base+'/Materials/M_Town_'+sn) else u.load_asset(base+'/Materials/M_Town_'+sn)
    if not u.MaterialEditingLibrary.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR):
     e=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionTextureSample);e.texture=tex;assert u.MaterialEditingLibrary.connect_material_property(e,'RGB',u.MaterialProperty.MP_BASE_COLOR)
     r=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant);r.r=.95;u.MaterialEditingLibrary.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS);mat.set_editor_property('two_sided',True);u.MaterialEditingLibrary.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat)
  m.set_material(i,mat or stone)
 u.EditorAssetLibrary.save_loaded_asset(m);meshes[name]={'path':m.get_path_name()}
# Roads use world XY coordinates to retain the courtyard's stone scale.
roadpath=base+'/Materials/M_Town_StoneRoad';road=u.load_asset(roadpath) if u.EditorAssetLibrary.does_asset_exist(roadpath) else tools.create_asset('M_Town_StoneRoad',base+'/Materials',u.Material,u.MaterialFactoryNew())
u.MaterialEditingLibrary.delete_all_material_expressions(road)
def re(cls):return u.MaterialEditingLibrary.create_material_expression(road,cls)
wp=re(u.MaterialExpressionWorldPosition);mask=re(u.MaterialExpressionComponentMask)
for k,v in [('r',True),('g',True),('b',False),('a',False)]:mask.set_editor_property(k,v)
assert u.MaterialEditingLibrary.connect_material_expressions(wp,'',mask,u.MaterialEditingLibrary.get_material_expression_input_names(mask)[0])
scale=re(u.MaterialExpressionConstant);scale.r=320;div=re(u.MaterialExpressionDivide)
assert u.MaterialEditingLibrary.connect_material_expressions(mask,'',div,'A');assert u.MaterialEditingLibrary.connect_material_expressions(scale,'',div,'B')
sample=re(u.MaterialExpressionTextureSample);sample.texture=u.load_asset('/Game/Art/L2/Ground/Textures/T_L2_StoneRoad_BaseColor')
assert sample.texture
assert u.MaterialEditingLibrary.connect_material_expressions(div,'',sample,'UVs')
tint=re(u.MaterialExpressionConstant3Vector);tint.constant=u.LinearColor(.66,.78,1.30,1);mul=re(u.MaterialExpressionMultiply)
assert u.MaterialEditingLibrary.connect_material_expressions(sample,'RGB',mul,'A');assert u.MaterialEditingLibrary.connect_material_expressions(tint,'',mul,'B');assert u.MaterialEditingLibrary.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
rough=re(u.MaterialExpressionConstant);rough.r=.97;u.MaterialEditingLibrary.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
u.MaterialEditingLibrary.recompile_material(road);u.EditorAssetLibrary.save_loaded_asset(road)
created=[]
def add(name,key,center,size,yaw=0,mat=None):
 mesh=u.load_asset(meshes[key]['path']) if key in meshes else u.load_asset(key);assert mesh,key
 a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*center),u.Rotator(pitch=0,yaw=yaw,roll=0));a.set_actor_label('L2Town_'+name);a.set_folder_path('L2/EnvironmentExtension/'+('Mountains' if 'Mountain' in name else 'Town'))
 c=a.static_mesh_component;c.set_static_mesh(mesh);e=mesh.get_bounds().box_extent
 a.set_actor_scale3d(u.Vector(size[0]/max(e.x*2,.01),size[1]/max(e.y*2,.01),size[2]/max(e.z*2,.01)))
 b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(*center)-b,False,False)
 a.tags=[u.Name(tag),u.Name('NoCollision')];a.set_actor_enable_collision(False);c.set_collision_profile_name('NoCollision')
 if mat:
  for i in range(max(1,len(mesh.static_materials))):c.set_material(i,mat)
 created.append(a);return a
cube='/Engine/BasicShapes/Cube'
add('TerrainExtension',cube,(0,0,-80),(120000,120000,80),mat=terrain)
roads=[(-2550,0,850,16000),(2500,0,850,16000),(0,2400,17500,850),(0,-2500,17500,850),(0,5700,19000,750),(-5400,800,750,14000),(5600,800,750,14000)]
for i,(x,y,w,d) in enumerate(roads):add('Street'+str(i),cube,(x,y,-37),(w,d,4),mat=road)
# Re-dress grey boundary walls; retain all original collision geometry.
for a in original:
 if a.get_actor_label()=='GardenBoundary':
  a.static_mesh_component.set_visibility(False)
  p=a.get_actor_location();_,e=a.get_actor_bounds(False)
  if e.x>e.y:
   n=round(e.x*2/200)
   for i in range(n):
    x=p.x-e.x+(i+.5)*(e.x*2/n);add('CourtyardStoneWall','Wall_UnevenBrick_Straight',(x,p.y,60),(e.x*2/n,50,120));add('CourtyardFence','Prop_MetalFence_Simple',(x,p.y,210),(e.x*2/n,28,180))
  else:
   n=round(e.y*2/200)
   for i in range(n):
    y=p.y-e.y+(i+.5)*(e.y*2/n);add('CourtyardStoneWall','Wall_UnevenBrick_Straight',(p.x,y,60),(e.y*2/n,50,120),90);add('CourtyardFence','Prop_MetalFence_Simple',(p.x,y,210),(e.y*2/n,28,180),90)
rng=random.Random(20261103)
houses=[(-3600,-3200,90),(-4900,-3000,90),(-6400,-3000,90),(-3500,-700,90),(-4700,700,90),(-6500,1200,90),(-3300,3500,0),(-4700,3500,0),(-6500,3600,0),(-1700,3500,0),(-250,3500,0),(1200,3500,0),(2800,3500,0),(3600,1000,-90),(3600,-650,-90),(3300,-3600,180),(1700,-3600,180),(100,-3600,180),(-1500,-3600,180),(4800,3500,0),(5200,-3500,180),(5400,1000,-90),(-8500,5000,90),(-7000,6800,0),(-2000,6800,0),(0,6900,0),(2600,6900,0),(6500,6300,-90)]
for hi,(cx,cy,yaw) in enumerate(houses):
 width=rng.choice([600,800,1000]);depth=rng.choice([800,1000,1200]);height=rng.choice([600,640,700])
 rad=math.radians(yaw);co=math.cos(rad);si=math.sin(rad)
 def hp(x,y,z):return (cx+x*co-y*si,cy+x*si+y*co,z)
 add('House%02d_Base'%hi,cube,hp(0,0,height*.23-40),(width,depth,height*.46),yaw,stone)
 add('House%02d_Upper'%hi,cube,hp(0,0,height*.73-40),(width,depth,height*.54),yaw,plasters[hi%4])
 # Detailed street-facing facade; solid masses behind the windows prevent empty silhouettes.
 for level in range(2):
  for j in range(width//200):
   x=-width/2+100+j*200
   add('House%02d_Facade'%hi,'Wall_UnevenBrick_Straight' if level==0 else 'Wall_Plaster_Straight',hp(x,-depth/2-8,-40+height*(level+.5)/2),(200,36,height/2),yaw)
   if j%2==0:
    add('House%02d_Window'%hi,'Window_Wide_Flat1',hp(x,-depth/2-32,-40+height*(level+.57)/2),(100,22,130),yaw)
 add('House%02d_Door'%hi,'Door_1_Flat',hp(0,-depth/2-40,70),(100,22,220),yaw)
 add('House%02d_Roof'%hi,'Roof_RoundTiles_6x8',hp(0,0,height-40+165),(width+110,depth+120,330),yaw)
 for x in [-width/2+8,width/2-8]:
  add('House%02d_Timber'%hi,cube,hp(x,-depth/2-28,height/2-40),(22,22,height),yaw,darkwood)
 add('House%02d_Beam'%hi,cube,hp(0,-depth/2-30,height/2-40),(width+30,22,22),yaw,darkwood)
# Repeated street furniture reinforces scale, outside the playable boundary.
for i,(x,y) in enumerate([(-2900,-4200),(-2900,1100),(-2000,2900),(800,2900),(2900,-1600),(1000,-3000)]):
 add('StreetBarrel'+str(i),'Barrel',(x,y,30),(95,95,140),rng.uniform(0,360))
 add('StreetCrate'+str(i),'Crate_Wooden',(x+110,y+50,10),(95,95,100),rng.uniform(0,360))
# Three reusable low-poly mountain meshes; all remain beyond the cloud route.
mountains=[]
for variant in range(3):
 nx=28;ny=20;verts=[];faces=[]
 for j in range(ny+1):
  v=j/ny;y=v*2-1
  for i in range(nx+1):
   uu=i/nx;x=uu*2-1
   a=math.exp(-((x-.28+variant*.08)**2/.30+(y+.12)**2/.65))
   b=.82*math.exp(-((x+.38)**2/.38+(y-.18+variant*.07)**2/.50))
   envelope=max(0,math.sin(math.pi*uu)*math.sin(math.pi*v))**.55
   z=1000*max(a,b)*envelope*(1+.04*math.sin(x*8+y*5+variant))
   verts.append((x*500,y*500,z))
 for j in range(ny):
  for i in range(nx):
   a=j*(nx+1)+i+1;b=a+1;c=a+nx+1;d=c+1;faces.extend([(a,b,c),(b,d,c)])
 lines=['o MountainRidgeSoft']+['v %.4f %.4f %.4f'%v for v in verts]+['vt %.4f %.4f'%((v[0]+500)/1000,(v[1]+500)/1000) for v in verts]+['f '+' '.join(str(v)+'/'+str(v) for v in f) for f in faces]
 path=out/('SM_L2_MountainRidgeSoft'+str(variant)+'.obj');path.write_text(chr(10).join(lines),encoding='utf8')
 mesh=asset(path,base+'/Meshes','SM_L2_MountainRidgeSoft'+str(variant),True);mountains.append(mesh.get_path_name())
for mat in mountmats:
 mat.set_editor_property('two_sided',True);u.MaterialEditingLibrary.recompile_material(mat);u.EditorAssetLibrary.save_loaded_asset(mat)
for layer in range(2):
 for i in range(16):
  ang=(i+.35*layer)*2*math.pi/16;radius=38000+layer*17000+rng.uniform(-2500,2500);x=5000+math.cos(ang)*radius;y=2000+math.sin(ang)*radius;h=rng.uniform(4500,7000) if layer==0 else rng.uniform(6500,10000)
  add('MountainRidge_%d_%02d'%(layer,i),mountains[i%3],(x,y,-1500+h/2),(rng.uniform(20000,30000),rng.uniform(16000,26000),h),rng.uniform(0,360),mountmats[layer*2+i%2])
# L1 art branch dff78b5: FixL1SkyLighting.py followed by TuneL1WarmLighting.py.
sun=next(a for a in original if isinstance(a,u.DirectionalLight))
sun.set_actor_rotation(u.Rotator(pitch=-35,yaw=-35,roll=0),False);lc=sun.get_component_by_class(u.DirectionalLightComponent);lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_intensity(24000);lc.set_light_color(u.LinearColor(1,.82,.62,1))
for k,v in [('use_temperature',False),('atmosphere_sun_light',True),('atmosphere_sun_light_index',0),('forward_shading_priority',1),('light_source_angle',2.5)]:lc.set_editor_property(k,v)
sky=next((a for a in original if isinstance(a,u.SkyAtmosphere)),None)
if not sky:sky=sub.spawn_actor_from_class(u.SkyAtmosphere,u.Vector())
sc=sky.get_component_by_class(u.SkyAtmosphereComponent)
for k,v in [('rayleigh_scattering_scale',.0331),('mie_scattering_scale',.003996),('atmosphere_height',60),('bottom_radius',6360)]:sc.set_editor_property(k,v)
sky.set_actor_label('L2_L1MatchedAtmosphere')
sl=next(a for a in original if isinstance(a,u.SkyLight));scl=sl.get_component_by_class(u.SkyLightComponent);scl.set_mobility(u.ComponentMobility.MOVABLE);scl.set_intensity(.65);scl.set_light_color(u.LinearColor(1,.94,.84,1));scl.set_editor_property('real_time_capture',False)
cubemap=u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap');assert cubemap,'L1 daylight cubemap missing'
scl.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP);scl.set_editor_property('cubemap',cubemap)
fill=sub.spawn_actor_from_class(u.DirectionalLight,u.Vector());fill.set_actor_label('L2_L1MatchedSoftFill');fill.set_folder_path('L2/EnvironmentExtension/Sky');fill.tags=[u.Name(tag)]
fl=fill.get_component_by_class(u.DirectionalLightComponent);fl.set_mobility(u.ComponentMobility.MOVABLE);fl.set_intensity(3000);fl.set_light_color(u.LinearColor(1,.90,.76,1));fl.set_cast_shadows(False);fl.set_editor_property('atmosphere_sun_light',False);fl.set_editor_property('forward_shading_priority',0);fill.set_actor_rotation(u.Rotator(pitch=-45,yaw=145,roll=0),False)
fog=next((a for a in original if isinstance(a,u.ExponentialHeightFog)),None)
if not fog:fog=sub.spawn_actor_from_class(u.ExponentialHeightFog,u.Vector(0,0,-100))
fog.set_actor_location(u.Vector(0,0,-100),False,False);fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
for k,v in [('fog_density',.0025),('fog_height_falloff',.2),('start_distance',4500),('fog_inscattering_luminance',u.LinearColor(.28,.25,.20,1))]:fc.set_editor_property(k,v)
pp=sub.spawn_actor_from_class(u.PostProcessVolume,u.Vector());pp.set_actor_label('L2_L1MatchedWarmExposure');pp.set_folder_path('L2/EnvironmentExtension/Sky');pp.tags=[u.Name(tag)];pp.set_editor_property('unbound',True);pp.set_editor_property('priority',20)
settings=pp.get_editor_property('settings')
for k,v in [('override_auto_exposure_bias',True),('auto_exposure_bias',0.0),('override_auto_exposure_method',True),('auto_exposure_method',u.AutoExposureMethod.AEM_MANUAL),('override_auto_exposure_apply_physical_camera_exposure',True),('auto_exposure_apply_physical_camera_exposure',True),('override_camera_iso',True),('camera_iso',100),('override_camera_shutter_speed',True),('camera_shutter_speed',125),('override_depth_of_field_fstop',True),('depth_of_field_fstop',8),('override_bloom_intensity',True),('bloom_intensity',.1)]:settings.set_editor_property(k,v)
pp.set_editor_property('settings',settings);scl.recapture_sky()
for a in original:
 if a.get_name() in protected:
  state=(pose(a),a.get_actor_enable_collision(),[(c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)])
  assert state==protected[a.get_name()],a.get_actor_label()
assert all(not a.get_actor_enable_collision() for a in created)
assert abs(lc.get_editor_property('intensity')-24000)<.01 and abs(scl.get_editor_property('intensity')-.65)<.001
assert ls.save_current_level()
report=dict(houses=len(houses),road_sections=len(roads),mountain_ridges=32,landscape_extent_cm=120000,new_mesh_actors=len(created),preserved_actors=len(protected),new_scenery_collision=False,sky_source_branch='l1-additional-assets',sky_source_commit='dff78b5',sun_lux=24000,fill_lux=3000,skylight=.65,fog_density=.0025,original_gameplay_bounds_unchanged=True)
(root/'Artifacts/L2-town-extension-report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('L2_TOWN_EXTENSION_OK '+str(report))
