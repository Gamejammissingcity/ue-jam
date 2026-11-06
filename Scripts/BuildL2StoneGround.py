"""L2 courtyard-only stone road and sparse non-colliding grass. Run after main art integration."""
import unreal as u,json,math,random
from pathlib import Path
root=Path(u.Paths.project_dir()); ls=u.get_editor_subsystem(u.LevelEditorSubsystem); sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors()); ground=next(a for a in actors if a.get_actor_label()=='Courtyard')
def state(a):
 return (tuple(round(v,4) for p in [a.get_actor_location(),a.get_actor_scale3d()] for v in [p.x,p.y,p.z])+tuple(round(v,4) for v in [a.get_actor_rotation().pitch,a.get_actor_rotation().yaw,a.get_actor_rotation().roll]),a.get_actor_enable_collision(),tuple((c.static_mesh.get_path_name() if c.static_mesh else '',str(c.get_collision_enabled())) for c in a.get_components_by_class(u.StaticMeshComponent)))
baseline={a.get_name():state(a) for a in actors if not a.actor_has_tag('L2GroundGrass')}
original_transforms={a.get_name():a.get_actor_transform() for a in actors}
for a in actors:
 if a.actor_has_tag('L2GroundGrass'):sub.destroy_actor(a)
tools=u.AssetToolsHelpers.get_asset_tools();folder='/Game/Art/L2/Ground'
source=root/'SourceArt/Quaternius/L2MegaKits/medieval-village-megakit/Medieval Village MegaKit[Standard]/glTF'
def imp(path,dest,name):
 target=dest+'/'+name
 if u.EditorAssetLibrary.does_asset_exist(target):return u.load_asset(target)
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=dest;t.destination_name=name;t.automated=True;t.save=True
 if path.suffix=='.obj':
  options=u.FbxImportUI();options.import_materials=False;options.import_textures=False;options.import_as_skeletal=False;options.automated_import_should_detect_type=False;options.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;options.static_mesh_import_data.combine_meshes=True;options.static_mesh_import_data.auto_generate_collision=False;t.options=options
 tools.import_asset_tasks([t]);assert t.imported_object_paths,str(path)
 return u.load_asset(t.imported_object_paths[0])
tex=imp(source/'T_UnevenBrick_BaseColor.png',folder+'/Textures','T_L2_StoneRoad_BaseColor')
normalpath=source/'T_UnevenBrick_Normal.png'
normal=imp(normalpath,folder+'/Textures','T_L2_StoneRoad_Normal') if normalpath.exists() else None
p=folder+'/M_L2_StoneRoad';m=u.load_asset(p) if u.EditorAssetLibrary.does_asset_exist(p) else tools.create_asset('M_L2_StoneRoad',folder,u.Material,u.MaterialFactoryNew())
u.MaterialEditingLibrary.delete_all_material_expressions(m)
def exp(cls,x,y):return u.MaterialEditingLibrary.create_material_expression(m,cls,x,y)
uv=exp(u.MaterialExpressionTextureCoordinate,-800,0);uv.u_tiling=8.125;uv.v_tiling=10.9375
sample=exp(u.MaterialExpressionTextureSample,-600,0);sample.texture=tex
assert u.MaterialEditingLibrary.connect_material_expressions(uv,'',sample,'UVs')
tint=exp(u.MaterialExpressionConstant3Vector,-600,220);tint.constant=u.LinearColor(.66,.78,1.30,1)
mul=exp(u.MaterialExpressionMultiply,-300,0);u.MaterialEditingLibrary.connect_material_expressions(sample,'RGB',mul,'A');u.MaterialEditingLibrary.connect_material_expressions(tint,'',mul,'B')
u.MaterialEditingLibrary.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
for prop,value,y in [(u.MaterialProperty.MP_ROUGHNESS,.96,300),(u.MaterialProperty.MP_SPECULAR,.12,400)]:
 e=exp(u.MaterialExpressionConstant,-100,y);e.r=value;u.MaterialEditingLibrary.connect_material_property(e,'',prop)
if normal:
 n=exp(u.MaterialExpressionTextureSample,-500,-250);n.texture=normal;n.sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL
 assert u.MaterialEditingLibrary.connect_material_expressions(uv,'',n,'UVs');u.MaterialEditingLibrary.connect_material_property(n,'RGB',u.MaterialProperty.MP_NORMAL)
u.MaterialEditingLibrary.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m);ground.static_mesh_component.set_material(0,m)
# Small original geometry asset: seven curved pointed blades, not a new collision surface.
art=root/'SourceArt/L2/Ground';art.mkdir(parents=True,exist_ok=True);rng=random.Random(20261102)
vertices=[];uvs=[];faces=[]
for blade in range(9):
 angle=blade*2.39996;cx=math.cos(angle)*rng.uniform(2,10);cy=math.sin(angle)*rng.uniform(2,10)
 h=rng.uniform(23,43);w=rng.uniform(3,5.5);lean=rng.uniform(6,15);side=(-math.sin(angle),math.cos(angle))
 base=len(vertices)
 for zf,wf in [(0,1),(.42,.8),(.78,.4),(1,0)]:
  for sign in [-1,1]:
   vertices.append((cx+math.cos(angle)*lean*zf*zf+side[0]*w*wf*sign,cy+math.sin(angle)*lean*zf*zf+side[1]*w*wf*sign,h*zf));uvs.append(((sign+1)/2,zf))
 for j in range(3):
  a=base+j*2+1;b=a+1;c=a+2;d=a+3;faces.extend([(a,b,c),(b,d,c)])
obj=['o L2_GrassTuft']+['v %.5f %.5f %.5f'%v for v in vertices]+['vt %.5f %.5f'%v for v in uvs]+['f '+' '.join(str(v)+'/'+str(v) for v in f) for f in faces]
objpath=art/'SM_L2_GrassTuft.obj';objpath.write_text('\n'.join(obj).replace('\\n','\n'),encoding='utf8')
mesh=imp(objpath,folder+'/Meshes','SM_L2_GrassTuft')
grassmats=[]
for i,color in enumerate([(.19,.29,.065),(.27,.37,.10),(.12,.23,.055)]):
 name='M_L2_Grass_'+str(i);path=folder+'/'+name
 gm=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 u.MaterialEditingLibrary.delete_all_material_expressions(gm);gm.set_editor_property('two_sided',True)
 e=u.MaterialEditingLibrary.create_material_expression(gm,u.MaterialExpressionConstant3Vector);e.constant=u.LinearColor(*color,1);u.MaterialEditingLibrary.connect_material_property(e,'',u.MaterialProperty.MP_BASE_COLOR)
 e=u.MaterialEditingLibrary.create_material_expression(gm,u.MaterialExpressionConstant);e.r=1;u.MaterialEditingLibrary.connect_material_property(e,'',u.MaterialProperty.MP_ROUGHNESS)
 u.MaterialEditingLibrary.recompile_material(gm);u.EditorAssetLibrary.save_loaded_asset(gm);grassmats.append(gm)
spots=[(-1860,-1500),(-1860,-1000),(-1860,-400),(-1860,350),(-1850,1600),(-1450,1630),(-900,1630),(-300,1630),(280,1630),(-1250,-1600),(-250,-1630),(80,-650),(-250,1150),(-900,1280),(-1550,1400),(80,1250)]
placed=[]
for i,(x,y) in enumerate(spots):
 for j in range(2):
  a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x+rng.uniform(-22,22),y+rng.uniform(-22,22),1),u.Rotator(pitch=0,yaw=rng.uniform(0,360),roll=0));a.set_actor_label('L2Ground_Grass_%02d_%d'%(i,j));a.set_folder_path('L2/Art/GroundGrass')
  a.tags=[u.Name('L2GroundGrass'),u.Name('NoCollision')]
  c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,grassmats[(i+j)%3]);c.set_collision_profile_name('NoCollision');a.set_actor_enable_collision(False)
  s=rng.uniform(.75,1.2);a.set_actor_scale3d(u.Vector(s,s,rng.uniform(.7,1.0)));b,e=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+u.Vector(0,0,1-(b.z-e.z)),False,False);placed.append(a)
for a in sub.get_all_level_actors():
 if a.get_name() in baseline:
  pass
  assert state(a)==baseline[a.get_name()],a.get_actor_label()+' before='+str(baseline[a.get_name()])+' after='+str(state(a))
assert all(not a.get_actor_enable_collision() for a in placed)
assert ls.save_current_level()
report=dict(material=p,source_texture=str(source/'T_UnevenBrick_BaseColor.png'),tile_size_cm=320,grass_patches=len(spots),grass_tufts=len(placed),preserved_existing_actors=len(baseline),collision_unchanged=True)
(root/'Artifacts/L2-ground-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('L2_STONE_GROUND_OK '+str(report))
