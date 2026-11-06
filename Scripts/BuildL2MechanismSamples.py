"""Two cosmetic L2 mechanism samples; collision and runtime configuration stay intact."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve(); out=root/'SourceArt/L2/MechanismSamples';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
actors=list(sub.get_all_level_actors());pieces=[a for a in actors if isinstance(a,u.WML2CloudPiece)]
targets={str(a.id):a for a in pieces if str(a.id) in ('SpringTarget1','Charge4')};assert len(targets)==2
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-mechanism-samples.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 c=a.mesh;r=a.get_actor_rotation()
 return [list(a.get_actor_location().to_tuple()),list(a.get_actor_scale3d().to_tuple()),[r.pitch,r.yaw,r.roll],list(a.size.to_tuple()),c.static_mesh.get_path_name(),str(c.get_collision_profile_name()),str(c.get_collision_enabled()),str(a.kind),str(a.requires_flag),str(a.sets_flag),a.duration,a.delay,list(a.motion.to_tuple()),a.period,a.boost,a.index,a.world_filter]
before={str(a.id):sig(a) for a in pieces}
for a in actors:
 if a.actor_has_tag('L2MechanismSample'):sub.destroy_actor(a)
lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools();base='/Game/Art/L2/MechanismSamples'
def material(name,color,roughness,metal=0,glow=4000):
 m=u.load_asset(base+'/M_'+name)
 if m:return m
 m=tools.create_asset('M_'+name,base,u.Material,u.MaterialFactoryNew())
 low=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);low.constant=u.LinearColor(*(v*.88 for v in color),1)
 high=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);high.constant=u.LinearColor(*(v*1.08 for v in color),1)
 noise=lib.create_material_expression(m,u.MaterialExpressionNoise);noise.set_editor_property('scale',.035);noise.set_editor_property('levels',2)
 mix=lib.create_material_expression(m,u.MaterialExpressionLinearInterpolate)
 lib.connect_material_expressions(low,'',mix,'A');lib.connect_material_expressions(high,'',mix,'B');lib.connect_material_expressions(noise,'',mix,'Alpha');lib.connect_material_property(mix,'',u.MaterialProperty.MP_BASE_COLOR)
 fill=lib.create_material_expression(m,u.MaterialExpressionConstant3Vector);fill.constant=u.LinearColor(*(v*glow for v in color),1);lib.connect_material_property(fill,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 for prop,value in [(u.MaterialProperty.MP_ROUGHNESS,roughness),(u.MaterialProperty.MP_METALLIC,metal)]:
  c=lib.create_material_expression(m,u.MaterialExpressionConstant);c.r=value;lib.connect_material_property(c,'',prop)
 lib.recompile_material(m);u.EditorAssetLibrary.save_loaded_asset(m);return m
mats={'Ceramic':material('DustyLavenderCeramic',(.31,.22,.36),.54),'Copper':material('AgedCopper',(.28,.14,.06),.64,.35),'Petal':material('CreamGoldInlay',(.65,.46,.19),.62),'Glass':material('FrostedMint',(.18,.48,.36),.78,.03),'Light':material('WarmLampCore',(.85,.65,.32),.9,0,14000)}
verts=[];faces=[]
def ellipsoid(center,radii,mat,n=32,rings=16):
 start=len(verts)
 for j in range(rings+1):
  phi=math.pi*j/rings
  for i in range(n):
   theta=math.tau*i/n;verts.append(tuple(center[k]+radii[k]*q for k,q in enumerate((math.sin(phi)*math.cos(theta),math.sin(phi)*math.sin(theta),math.cos(phi)))))
 for j in range(rings):
  for i in range(n):
   a=start+j*n+i+1;b=start+j*n+(i+1)%n+1;c=a+n;d=b+n
   if j>0:faces.append((mat,(a,c,b)))
   if j<rings-1:faces.append((mat,(b,c,d)))
def torus(center,radius,tube,mat,axis='z',n=48,k=8):
 start=len(verts)
 for i in range(n):
  t=math.tau*i/n
  for j in range(k):
   p=math.tau*j/k;q=((radius+tube*math.cos(p))*math.cos(t),(radius+tube*math.cos(p))*math.sin(t),tube*math.sin(p))
   if axis=='x':q=(q[2],q[0],q[1])
   verts.append(tuple(center[d]+q[d] for d in range(3)))
 for i in range(n):
  for j in range(k):
   a=start+i*k+j+1;b=start+((i+1)%n)*k+j+1;c=start+((i+1)%n)*k+(j+1)%k+1;d=start+i*k+(j+1)%k+1
   faces.extend([(mat,(a,b,c)),(mat,(a,c,d))])
def export(name):
 obj=out/(name+'.obj');lines=['o '+name,'s 1']+['v %.6f %.6f %.6f'%v for v in verts]+['vt %.6f %.6f'%((v[1]+100)/200,(v[2]+120)/240) for v in verts]
 current=None
 for mat,f in faces:
  if mat!=current:lines.append('usemtl '+mat);current=mat
  lines.append('f '+' '.join(str(i)+'/'+str(i) for i in f))
 obj.write_text('\n'.join(lines),encoding='utf-8')
 task=u.AssetImportTask();task.filename=str(obj);task.destination_path=base+'/Meshes';task.destination_name=name;task.automated=True;task.save=True;task.replace_existing=True
 opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS
 task.options=opt;tools.import_asset_tasks([task]);assert task.imported_object_paths;mesh=u.load_asset(task.imported_object_paths[0]);assert mesh
 for i,slot in enumerate(mesh.static_materials):
  key=str(slot.material_slot_name)
  assert key in mats,key
  u.get_editor_subsystem(u.StaticMeshEditorSubsystem).set_material(mesh,i,mats[key]) if False else None
 return mesh
# Small ceramic medallion, copper bezel, six cream petal inlays on both faces.
ellipsoid((0,0,0),(13,47,55),'Copper');ellipsoid((0,0,0),(15,43,51),'Ceramic')
for side in (-1,1):
 for i in range(6):
  t=math.tau*i/6;ellipsoid((side*15,19*math.sin(t),19*math.cos(t)),(2.5,7,10),'Petal',16,8)
 ellipsoid((side*17,0,0),(2.5,7,7),'Petal',16,8)
torus((0,0,64),10,3,'Copper','x');ellipsoid((0,0,-60),(5,8,10),'Petal',16,8)
charm=export('SM_CeramicFlowerCharm');verts=[];faces=[]
# Frosted lantern: mint body, warm central lens, aged copper hoops and frame.
ellipsoid((0,0,0),(57,57,67),'Glass');ellipsoid((0,0,-48),(48,48,12),'Copper');ellipsoid((0,0,52),(38,38,12),'Copper')
for z,r in [(-43,47),(42,45)]:torus((0,0,z),r,3.5,'Copper')
for i in range(4):
 t=math.tau*(i+.125)/4;ellipsoid((43*math.cos(t),43*math.sin(t),0),(3.5,3.5,48),'Copper',16,12)
for x,y in [(-52,0),(52,0),(0,-52),(0,52)]:ellipsoid((x,y,0),(12 if x else 20,20 if x else 12,29),'Light',24,12)
torus((0,0,78),17,3.5,'Copper','x');ellipsoid((0,0,-65),(8,8,12),'Petal',16,8)
lamp=export('SM_FrostedMintLantern')
for id,mesh,yaw in [('SpringTarget1',charm,27),('Charge4',lamp,0)]:
 p=targets[id];p.mesh.set_visibility(False,False)
 a=sub.spawn_actor_from_class(u.StaticMeshActor,p.get_actor_location());a.set_actor_label('MechanismSample_'+id);a.tags=[u.Name('L2MechanismSample'),u.Name('Memory'),u.Name('NoCollision')];a.set_folder_path('L2/Art/MechanismSamples')
 c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);a.set_actor_enable_collision(False)
 for i,slot in enumerate(mesh.static_materials):c.set_material(i,mats[str(slot.material_slot_name)])
 a.attach_to_actor(p,'',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False);a.set_actor_rotation(u.Rotator(0,yaw,0),False)
assert all(sig(p)==before[str(p.id)] for p in pieces),'Gameplay properties changed'
assert ls.save_current_level()
report=dict(samples=list(targets),gameplay_and_collision_unchanged=True,preserved_pieces=len(pieces),charge_visual_attached_to_original_motion=True,backup=str(backup))
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');u.log('L2_MECHANISM_SAMPLES_OK '+json.dumps(report))
