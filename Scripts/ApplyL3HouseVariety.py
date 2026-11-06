"""L2 house variety for L3: preserve old actors, collision, planting and street footprints."""
import ast,hashlib,json,math,shutil
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/HouseVariety';TAG='L3_HouseVariety'
scene=u.get_editor_subsystem(u.EditorActorSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(scene.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in actors),'Already applied'
tree=ast.parse((ROOT/'Scripts/ApplyL3ReusableArt.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('xyz','sig','load')],type_ignores=[]),'helpers','exec'))
before={a.get_name():sig(a) for a in actors};(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=ROOT/'Saved/L3HouseVariety/Before/L3_MemoryMaze.umap';backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():assert backup.read_bytes()==mapfile.read_bytes(),'Backup differs'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
manifest=json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text());parts={p['name']:p for p in manifest['parts']};bylabel={a.get_actor_label():a for a in actors}
meshes=[load('/Game/Art/L2/PCGBuildings/Meshes/SM_SM_L2_Building%02d'%i) for i in range(8)]
styles=['Ivory','Sage','Ochre','Rose','Mist','Chalk'];keys=['Wood_Light','Wood','Plaster','RoofTiles_Red','Stone_Dark','Stone_Light','Windows']
palettes={style:{key:load('/Game/Art/L2/BuildingStyle/Colors/MI_'+style+'_'+key) for key in keys} for style in styles}
counts=[0]*8;records=[];new=[];retired=[]
for i,name in enumerate(manifest['buildings']):
 # Retain a quarter of the existing Inn/House_1 streetscape and all five roof supports.
 if i%4==0:continue
 old=bylabel['L3Reuse_'+name];oldmesh=old.static_mesh_component.static_mesh;assert oldmesh
 old_origin,old_extent=old.get_actor_bounds(False)
 body=parts[name+'_Body'];x,y,z=body['position'];w,d,h=body['size'];bottom=old_origin.z-old_extent.z
 if len(records)<8:index=len(records)
 else:
  pool=[3,7] if ('Tower' in name or 'Skyline' in name and i%3==0) else [1,5] if ('Shop' in name or 'OldStreet' in name and i%2) else [2,6] if ('Alley' in name or 'FinalStreet' in name) else [0,4,1,5,2,6]
  index=min(pool,key=lambda n:(counts[n],(n+i)%8))
 mesh=meshes[index];b=mesh.get_bounds();size=b.box_extent*2
 hub=(5400,8000) if body['world']==0 else (19200,8000) if x<27000 else (34000,8000)
 yaw=round((math.degrees(math.atan2(hub[1]-y,hub[0]-x))+90)/90)*90
 angle=math.radians(yaw);rotated_x=abs(math.cos(angle))*size.x+abs(math.sin(angle))*size.y;rotated_y=abs(math.sin(angle))*size.x+abs(math.cos(angle))*size.y
 scale=min(old_extent.x*2/rotated_x,old_extent.y*2/rotated_y,(h+190)/size.z)
 assert scale>0
 a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw));a.set_actor_label('L3Variety_'+name);a.set_folder_path('L3/Art/HouseVariety/'+['Residential','Merchant','Narrow','Tower'][index%4])
 c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);a.set_actor_enable_collision(False)
 a.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if body['world']==0 else 'Memory')]
 style=styles[(len(records)*5+len(records)//6)%6]
 for slot in range(len(mesh.static_materials)):
  mat=mesh.get_material(slot);assert mat,(index,slot)
  role=next((key for key in keys if mat.get_name().endswith('_'+key)),None)
  c.set_material(slot,palettes[style][role] if role else mat)
 a.set_actor_scale3d(u.Vector(scale,scale,scale));o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+old_origin.x-o.x,p.y+old_origin.y-o.y,p.z+bottom-o.z+e.z),False,False)
 o,e=a.get_actor_bounds(False)
 assert o.x-e.x>=old_origin.x-old_extent.x-.01 and o.x+e.x<=old_origin.x+old_extent.x+.01
 assert o.y-e.y>=old_origin.y-old_extent.y-.01 and o.y+e.y<=old_origin.y+old_extent.y+.01
 assert o.z+e.z<=bottom+h+190+.01
 old.static_mesh_component.set_visibility(False,False);old.static_mesh_component.set_cast_shadow(False)
 counts[index]+=1;new.append(a);retired.append(old.get_actor_label());records.append(dict(actor=a.get_actor_label(),replaces=old.get_actor_label(),template=index,role=['Residential','Merchant','Narrow','Tower'][index%4],mesh=mesh.get_path_name(),palette=style,position=xyz(a.get_actor_location()),scale=scale,yaw=yaw,world=body['world'],footprint_within_previous=True))
assert min(counts)>0 and len({r['palette'] for r in records})==6
assert all(sig(a)==before[a.get_name()] for a in actors),'Original gameplay/vegetation/mesh properties changed'
instances=sum(c.get_instance_count() for a in actors if a.actor_has_tag('L3_L2Environment') for c in a.get_components_by_class(u.InstancedStaticMeshComponent))
assert instances==17034,instances
assert all(not a.get_actor_enable_collision() for a in new)
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in protected_maps.items())
assert ed.save_current_level()
report=dict(source_branch='delivery/l2-cloud-20261028',source_commit='7c5c180',new_actors=len(new),replaced_buildings=len(new),retained_buildings=55-len(new),template_counts=counts,palettes=styles,total_visible_house_mesh_types=10,protected_original_actors=len(actors),original_gameplay_unchanged=True,vegetation_instances=instances,protected_maps=protected_maps,retired_visuals=retired,actors=records)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');u.log('L3_HOUSE_VARIETY_OK '+str(counts))
