"""One cloud silhouette sample; the original cube remains the invisible collision."""
import unreal as u
from pathlib import Path
import math,json
root=Path(u.Paths.project_dir()).resolve()
ls=u.get_editor_subsystem(u.LevelEditorSubsystem); sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
allactors=list(sub.get_all_level_actors())
p=next(a for a in allactors if isinstance(a,u.WML2CloudPiece) and str(a.id)=='DoubleJumpLesson')
assert p.kind==u.L2CloudKind.PLATFORM
out=root/'SourceArt/L2/CloudSample';out.mkdir(parents=True,exist_ok=True)
backup=root/'Artifacts/L2CloudArtBackup/L2_Apothecary.before-cloud-sample.umap'
if not backup.exists():backup.write_bytes((root/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
def sig(a):
 c=a.mesh; t=a.get_actor_transform()
 return dict(location=list(a.get_actor_location().to_tuple()),scale=list(a.get_actor_scale3d().to_tuple()),rotation=[a.get_actor_rotation().pitch,a.get_actor_rotation().yaw,a.get_actor_rotation().roll],size=list(a.size.to_tuple()),mesh=c.static_mesh.get_path_name(),profile=str(c.get_collision_profile_name()),collision=str(c.get_collision_enabled()),kind=str(a.kind),duration=a.duration,delay=a.delay)
before=sig(p)
for a in allactors:
 if a.actor_has_tag('L2CloudSample') or (a.get_actor_label().startswith('CloudTrim_DoubleJumpLesson_') and 'Direction' not in a.get_actor_label()):sub.destroy_actor(a)
# A closed, smooth scalloped mesh with a flat landing crown.
n=120;verts=[(0,0,30)];rings=[]
for layer in range(6):
 ids=[]
 for i in range(n):
  a=i*math.tau/n;c=math.cos(a);s=math.sin(a)
  square=250/max(abs(c),abs(s))
  puff=278/(abs(c)**6+abs(s)**6)**(1/6)+36+22*math.cos(10*a+.35)+8*math.sin(7*a)
  outer=max(square+20,puff)
  radius,z=[(square*.62,30),(square,30),(outer*.98,18),(outer,-25),(outer*.90,-82),(outer*.62,-120)][layer]
  ids.append(len(verts)+1);verts.append((radius*c,radius*s,z))
 rings.append(ids)
faces=[]
for i in range(n):faces.append((1,rings[0][i],rings[0][(i+1)%n]))
for lower,upper in zip(rings[:-1],rings[1:]):
 for i in range(n):
  j=(i+1)%n;faces.extend([(lower[i],upper[i],upper[j]),(lower[i],upper[j],lower[j])])
verts.append((0,0,-130));bottom=len(verts)
for i in range(n):faces.append((rings[-1][i],bottom,rings[-1][(i+1)%n]))
obj=out/'SM_CloudPlatformSample.obj'
obj.write_text('\n'.join(['o CloudPlatformSample','s 1']+['v %.6f %.6f %.6f'%v for v in verts]+['vt %.6f %.6f'%((v[0]+400)/800,(v[1]+400)/800) for v in verts]+['f '+' '.join(str(i)+'/'+str(i) for i in f) for f in faces]),encoding='utf-8')
task=u.AssetImportTask();task.filename=str(obj);task.destination_path='/Game/Art/L2/CloudSample';task.destination_name='SM_CloudPlatformSample';task.automated=True;task.save=True;task.replace_existing=True
opt=u.FbxImportUI();opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS
task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
mesh=u.load_asset(task.imported_object_paths[0]);assert mesh
# Keep the original mesh, transform, collision and all gameplay fields intact.
p.mesh.set_visibility(False,False)
a=sub.spawn_actor_from_class(u.StaticMeshActor,p.get_actor_location());a.set_actor_label('CloudSample_DoubleJumpLesson');a.tags=[u.Name('L2CloudSample'),u.Name('Memory'),u.Name('NoCollision')];a.set_folder_path('L2/Art/CloudSample')
c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_material(0,u.load_asset('/Game/Art/L2/CloudTrim/M_V4_Ivory'));c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False);a.set_actor_enable_collision(False)
assert sig(p)==before,(before,sig(p))
assert ls.save_current_level()
report=dict(target='DoubleJumpLesson',original_collision=before,collision_unchanged=True,visual_mesh=mesh.get_path_name(),backup=str(backup))
(out/'sample-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('L2_CLOUD_SAMPLE_OK '+json.dumps(report))
