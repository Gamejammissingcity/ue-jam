"""Dimension-aware cloud treads. Rounded physical-size lobes, unchanged gameplay sources."""
import unreal as u,math,json,ast,re,hashlib,shutil,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RoundedCloudSteps';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors())
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ValidateL3CloudMechanismRepair.py',('canonical',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeRoundedCloudSteps.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp};cream=load('/Game/Art/L2/CloudRendering/M_CreamCloud');cache={};meshinfo=[];changed=[]
def build(width,depth,variant):
 key=(round(width,3),round(depth,3),variant)
 if key in cache:return cache[key]
 hx=width/2;hy=depth/2;points=[]
 # CCW rounded rectangle: straight edges and quarter-circle corners share matching tangents.
 def edge(start,end,normal):
  length=math.dist(start,end);n=max(2,math.ceil(length/18))
  for i in range(n):
   t=i/n;points.append((start[0]*(1-t)+end[0]*t,start[1]*(1-t)+end[1]*t,normal[0],normal[1]))
 def arc(center,start):
  for i in range(10):
   angle=start+i/10*math.pi/2;points.append((center[0],center[1],math.cos(angle),math.sin(angle)))
 edge((hx,hy),(-hx,hy),(0,1));arc((-hx,hy),math.pi/2)
 edge((-hx,hy),(-hx,-hy),(-1,0));arc((-hx,-hy),math.pi)
 edge((-hx,-hy),(hx,-hy),(0,-1));arc((hx,-hy),math.pi*1.5)
 edge((hx,-hy),(hx,hy),(1,0));arc((hx,hy),0)
 # Arc-length controls lobe spacing in centimetres, independently of tread aspect ratio.
 dist=[0.]
 for i in range(1,len(points)):
  a=points[i-1];b=points[i];dist.append(dist[-1]+math.hypot(b[0]+24*b[2]-a[0]-24*a[2],b[1]+24*b[3]-a[1]-24*a[3]))
 a=points[-1];b=points[0];perimeter=dist[-1]+math.hypot(b[0]+24*b[2]-a[0]-24*a[2],b[1]+24*b[3]-a[1]-24*a[3]);lobes=max(5,round(perimeter/125));phase=variant*2.1
 verts=[(0,0,0)];rings=[]
 for radius,z,amplitude,shrink in [(5,0,0,1),(13,-2,1.5,1),(24,-9,5,1),(29,-21,7,1),(25,-36,6,1),(14,-48,3,1),(5,-54,0,1),(2,-59,0,.82)]:
  ring=[]
  for i,(x,y,nx,ny) in enumerate(points):
   wave=math.sin(dist[i]/perimeter*math.tau*lobes+phase)*.7+math.sin(dist[i]/perimeter*math.tau*(lobes+2)+phase*.5)*.3;r=radius+amplitude*wave;ring.append(len(verts)+1);verts.append(((x+nx*r)*shrink,(y+ny*r)*shrink,z))
  rings.append(ring)
 faces=[];n=len(points)
 for i in range(n):faces.append((1,rings[0][i],rings[0][(i+1)%n]))
 for upper,lower in zip(rings[:-1],rings[1:]):
  for i in range(n):
   j=(i+1)%n;faces.extend([(upper[i],lower[i],lower[j]),(upper[i],lower[j],upper[j])])
 verts.append((0,0,-60));bottom=len(verts)
 for i in range(n):faces.append((rings[-1][i],bottom,rings[-1][(i+1)%n]))
 name='SM_CloudTread_%d_%d_V%d'%(round(width*10),round(depth*10),variant);obj=O/(name+'.obj');obj.write_text('\n'.join(['o '+name,'s 1']+['v %.6f %.6f %.6f'%v for v in verts]+['vt %.6f %.6f'%((v[0]+hx+40)/(width+80),(v[1]+hy+40)/(depth+80)) for v in verts]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces]),encoding='utf8')
 task=u.AssetImportTask();task.filename=str(obj);task.destination_path='/Game/Art/L3/CloudSteps';task.destination_name=name;task.automated=True;task.replace_existing=True;task.save=True;opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS;task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths;m=load(task.imported_object_paths[0]);bounds=m.get_bounds();assert abs(bounds.origin.z+bounds.box_extent.z)<.01
 cache[key]=m;meshinfo.append(dict(mesh=m.get_path_name(),width=width,depth=depth,variant=variant,triangles=len(faces),flat_crown_z=0,closed=True));return m
for a in actors:
 if not isinstance(a,u.WML3CloudVisual):continue
 source=a.get_editor_property('source')
 if not isinstance(source,u.WML3Block):continue
 ident=str(source.get_editor_property('id'))
 if not (source.get_editor_property('stair_group') or ident.startswith(('CloudEntryStairs','AnchorA_Permanent','AnchorB_Permanent'))):continue
 c=a.get_editor_property('display');assert '/CloudSample/' in c.static_mesh.get_path_name(),'Already replaced'
 original=source.get_editor_property('mesh');b=original.static_mesh.get_bounds();s=source.get_actor_scale3d();width=b.box_extent.x*2*s.x;depth=b.box_extent.y*2*s.y;rot=source.get_actor_rotation();assert abs(rot.pitch)+abs(rot.roll)<.01
 variant=sum(ord(x) for x in ident)%3;m=build(width,depth,variant);center,e=source.get_actor_bounds(False);p=u.Vector(center.x,center.y,center.z+e.z);a.set_actor_rotation(rot,False);a.set_actor_location(p,False,False);a.set_editor_property('offset',p-source.get_actor_location());c.set_static_mesh(m);c.set_relative_scale3d(u.Vector(1,1,1));c.set_relative_location(u.Vector(),False,False)
 for i in range(c.get_num_materials()):c.set_material(i,cream)
 changed.append(dict(actor=a.get_name(),source=source.get_name(),id=ident,mesh=m.get_path_name(),position=xyz(p),rotation=[rot.pitch,rot.yaw,rot.roll],width=width,depth=depth))
assert len(changed)==117,len(changed);edited={r['actor'] for r in changed}
assert all(canonical(json.loads(norm(before[a.get_name()])))==canonical(json.loads(norm(fullsig(a)))) for a in actors if a.get_name() not in edited),'Unrelated actor changed'
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'report.json').write_text(json.dumps(dict(replacements=changed,mesh_variants=meshinfo,original_actor_count=len(actors),final_actor_count=len(sc.get_all_level_actors()),collision_and_gameplay_unchanged=True,L2_cloud_assets_unchanged=True,other_maps_unchanged=True,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2),encoding='utf8');u.log('ROUNDED_CLOUD_STEPS_OK '+str(len(changed)))
