"""L3 visual-only reuse pass. Never rebuild gameplay. Run with UE Python commandlet."""
import hashlib, json, math, shutil
from pathlib import Path
import unreal as u
ROOT=Path(u.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L3/ReusableArt'
TAG='L3_ReusableArt'
MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze'
scene=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
assets=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ed.load_level(MAP)
original=list(scene.get_all_level_actors())
assert not any(a.actor_has_tag(TAG) for a in original),'Already applied: inspect saved pass instead of duplicating.'
mapfile=ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap'
backup=ROOT/'Saved/L3ReusableArt/Before/L3_MemoryMaze.umap'
backup.parent.mkdir(parents=True,exist_ok=True)
if backup.exists():
    assert backup.read_bytes()==mapfile.read_bytes(),'Map differs from backup; stop.'
else:shutil.copy2(mapfile,backup)
protected_maps={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
def xyz(v):return [round(v.x,5),round(v.y,5),round(v.z,5)]
def sig(a):
    c=a.get_component_by_class(u.StaticMeshComponent)
    r=a.get_actor_rotation()
    result=dict(type=a.get_class().get_path_name(),position=xyz(a.get_actor_location()),scale=xyz(a.get_actor_scale3d()),rotation=[r.pitch,r.yaw,r.roll],tags=[str(t) for t in a.tags],collision=a.get_actor_enable_collision())
    if c:
        result.update(mesh=c.static_mesh.get_path_name() if c.static_mesh else None,collision_mode=str(c.get_collision_enabled()),profile=str(c.get_collision_profile_name()),responses=[str(c.get_collision_response_to_channel(ch)) for ch in [getattr(u.CollisionChannel,n) for n in dir(u.CollisionChannel) if n.upper().endswith(('PAWN','VISIBILITY','CAMERA'))]],materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())])
    for name in ['id','kind','world_filter','requires_flag','sets_flag','extent','safe_point','destination_world','arrival_yaw','arrival_third','cp_index','stair_group','orientation','target','timed','chapter','spawn_point','route']:
        try:result[name]=str(a.get_editor_property(name))
        except Exception:pass
    return result
before={a.get_name():sig(a) for a in original}
(OUT/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
bylabel={a.get_actor_label():a for a in original}
manifest=json.loads((ROOT/'Docs/L3/Validation/L3_SETDRESS_MANIFEST.json').read_text(encoding='utf-8-sig'))
parts={p['name']:p for p in manifest['parts']}
made=[];retired=[];records=[]
def load(path):
    a=u.load_asset(path)
    assert a,path
    return a
BASE='/Game/Art/L1/'
inn=load(BASE+'Meshes/StructureRepair/SM_CC0_Inn')
house=load(BASE+'Meshes/StructureRepair/SM_CC0_House_1')
plank=load(BASE+'Supplement/Meshes/Addition/SM_L1Supp_2_001')
post=load(BASE+'Supplement/Meshes/Addition/SM_L1Supp_1_001')
stone_mat=load(BASE+'Materials/StructureRepair/MI_ChannelStone')
water_mat=load(BASE+'Materials/StructureRepair/MI_Water')
def native_materials(mesh):
    mats=[]
    for slot in mesh.static_materials:
        key=str(slot.get_editor_property('imported_material_slot_name'))
        if mesh==house:
            key=next((name for name in ['Wood_Light','Wood','Stone_Dark','Stone_Light','Windows','Plaster','RoofTiles_Red'] if key.startswith(name)), 'RoofTiles_Red' if 'Roof' in key else 'Plaster')
        path=BASE+('Materials/StructureRepair/MI_Inn_' if mesh in (inn,house) else 'Supplement/Materials/Cel/MI_L1Supp_Cel_')+key
        mats.append(load(path))
    return mats
materials={m.get_name():native_materials(m) for m in [inn,house,plank,post]}
for mesh in [plank,post]:materials[mesh.get_name()]=[load(BASE+'Materials/StructureRepair/MI_Timber') for slot in mesh.static_materials]
def add(name,mesh,center,k=1,world=1,rotation=(0,0,0),mats=None,category='Architecture'):
    a=scene.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(pitch=rotation[0],yaw=rotation[1],roll=rotation[2]))
    a.set_actor_label('L3Reuse_'+name);a.set_folder_path('L3/Art/Reusable/'+category)
    c=a.static_mesh_component;c.set_static_mesh(mesh)
    c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
    a.set_actor_enable_collision(False)
    a.tags=[u.Name(TAG),u.Name('NoCollision'),u.Name('Reality' if world==0 else 'Memory')]
    a.set_actor_scale3d(u.Vector(k,k,k))
    for i,m in enumerate(mats or materials.get(mesh.get_name(),[])):c.set_material(i,m)
    o,e=a.get_actor_bounds(False);p=a.get_actor_location()
    a.set_actor_location(u.Vector(p.x+center[0]-o.x,p.y+center[1]-o.y,p.z+center[2]-o.z),False,False)
    made.append(a);records.append(dict(actor=a.get_actor_label(),mesh=mesh.get_path_name(),position=xyz(a.get_actor_location()),scale=k,world=world,category=category))
    return a

def retire(a):
    assert a.actor_has_tag('L3_SetDress') or (a.get_actor_label().startswith('Roof_') and a.get_class().get_name()=='WML3Block'),a.get_actor_label()
    c=a.get_component_by_class(u.StaticMeshComponent);assert c
    c.set_visibility(False,False);c.set_cast_shadow(False)
    retired.append(a.get_actor_label())

# A full house replaces the decorative group. Uniform fit stays within its old width/depth.
for i,name in enumerate(manifest['buildings']):
    body=parts[name+'_Body'];x,y,z=body['position'];w,d,h=body['size']
    mesh=inn if i%4==0 else house
    b=mesh.get_bounds();size=xyz(b.box_extent*2)
    k=min(w/size[0],d/size[1],(h+190)/size[2])
    add(name,mesh,(x,y,z-h/2+size[2]*k/2),k,body['world'])
    for p in manifest['parts']:
        if p['name'].startswith(name+'_') and not p['name'].endswith('_Plinth'):retire(bylabel['L3Art_'+p['name']])

# Preserve five roof collision proxies; cover their surfaces with native, uniformly scaled boards.
b=plank.get_bounds();dx,dy,dz=b.box_extent.z*2,b.box_extent.y*2,b.box_extent.x*2
for i in range(5):
    actor=bylabel['Roof_'+str(i)];s=actor.get_actor_scale3d();p=actor.get_actor_location()
    width,depth=s.x*100,s.y*100;top=p.z+s.z*50
    nx=math.ceil(width/dx);ny=math.ceil(depth/dy);k=min(width/nx/dx,depth/ny/dy)
    for ix in range(nx):
        for iy in range(ny):
            add('Roof_%d_Board_%d_%d'%(i,ix,iy),plank,(p.x-width/2+(ix+.5)*width/nx,p.y-depth/2+(iy+.5)*depth/ny,top+dz*k/2),k,1,(90,0,0),category='Timber')
    retire(actor)

# Replace the five remaining decorative roof-support blocks with complete houses.
for i in range(5):
    name='M_RoofBuilding_'+str(i);p=parts[name];x,y,z=p['position'];w,d,h=p['size']
    b=house.get_bounds().box_extent*2;k=min(w/b.x,d/b.y,h/b.z)
    add(name,house,(x,y,z+h/2-b.z*k/2),k,1)
    retire(bylabel['L3Art_'+name])
# Archive's existing timber beams/posts: cover with uniformly scaled native posts end-to-end.
pb=post.get_bounds();ps=pb.box_extent*2
for name,part in parts.items():
    if part['category']!='Archive' or not ('Column' in name or 'Rafter' in name or name=='Archive_EntryLintel'):continue
    size=part['size'];axis=max(range(3),key=lambda j:size[j]);cross=[j for j in range(3) if j!=axis]
    k=min(size[cross[0]]/ps.x,size[cross[1]]/ps.y)
    count=max(1,math.ceil(size[axis]/(ps.z*k)));k=min(k,size[axis]/count/ps.z)
    rotation=(0,0,0) if axis==2 else (90,0,0) if axis==0 else (0,0,90)
    for n in range(count):
        center=list(part['position']);center[axis]+= -size[axis]/2+(n+.5)*size[axis]/count
        add(name+'_'+str(n),post,center,k,part['world'],rotation,category='Timber')
    retire(bylabel['L3Art_'+name])

# Extract an existing bevelled masonry block, removing the L1-specific canal bend/layout.
lines=(OUT/'channel-source.obj').read_text().splitlines()
vertices=[[float(x) for x in line.split()[1:]] for line in lines if line.startswith('v ')][16:32]
lo=[min(v[j] for v in vertices) for j in range(3)];hi=[max(v[j] for v in vertices) for j in range(3)]
obj=['o SM_L3_ReusedCanalStone','s off']
obj+=['v %.5f %.5f %.5f'%tuple(v[j]-(lo[j]+hi[j])/2 for j in range(3)) for v in vertices]
for line in lines:
    if line.startswith('f '):
        ids=[int(x) for x in line.split()[1:]]
        if min(ids)>=17 and max(ids)<=32:obj.append('f '+' '.join(str(x-16) for x in ids))
source=OUT/'SM_L3_ReusedCanalStone.obj';source.write_text('\n'.join(obj)+'\n',encoding='ascii')
path='/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone'
u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'Interchange.FeatureFlags.Import.OBJ 0')
opts=u.FbxImportUI();opts.import_mesh=True;opts.import_as_skeletal=False;opts.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;opts.automated_import_should_detect_type=False;opts.import_materials=False;opts.import_textures=False
opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.auto_generate_collision=False
if not assets.does_asset_exist(path):
    task=u.AssetImportTask();task.filename=str(source);task.destination_path='/Game/Art/L3/Meshes';task.destination_name='SM_L3_ReusedCanalStone';task.automated=True;task.save=True;task.options=opts
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
stone=load(path);stone.set_material(0,stone_mat);assert assets.save_loaded_asset(stone)
sb=stone.get_bounds().box_extent*2
for name in ['R_CanalBank10140','R_CanalBank10860']:
    part=parts[name];x,y,z=part['position'];w,length,h=part['size'];k=w/sb.x
    rows=max(1,math.ceil(h/(sb.z*k)));k=min(k,h/rows/sb.z)
    count=math.ceil(length/(sb.y*k))
    for row in range(rows):
        for j in range(count):
            add(name+'_%d_%d'%(row,j),stone,(x,y-length/2+(j+.5)*length/count,z-h/2+(row+.5)*h/rows),k,0,mats=[stone_mat],category='Canal')
    retire(bylabel['L3Art_'+name])
# Memory canal gains the same edging; its old water plane remains at exactly the original height.
p=parts['M_CanalWater'];x,y,z=p['position'];w,length,h=p['size'];k=1.2
for side in [-1,1]:
    count=math.ceil(length/(sb.y*k))
    for j in range(count):add('MemoryBank_%d_%d'%(side,j),stone,(x+side*(w/2+sb.x*k/2),y-length/2+(j+.5)*length/count,z+sb.z*k/2),k,1,mats=[stone_mat],category='Canal')
# New water displays reuse an existing material, preserving the original planes and their settings.
for name in ['R_CanalWater','M_CanalWater','R_LowerCanal','M_LowerCanal']:
    p=parts[name];a=bylabel['L3Art_'+name];c=a.static_mesh_component
    new=add(name,c.static_mesh,p['position'],1,p['world'],mats=[water_mat],category='Canal')
    new.set_actor_scale3d(a.get_actor_scale3d());new.set_actor_location(a.get_actor_location(),False,False)
    retire(a)

assert all(sig(a)==before[a.get_name()] for a in original),'Original gameplay/mesh/material properties changed'
for a in made:
    c=a.static_mesh_component
    assert not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
    assert a.actor_has_tag('NoCollision')
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value for p,value in protected_maps.items())
assert ed.save_current_level()
report=dict(baseline='26e645d',buildings=len(manifest['buildings'])+5,new_actors=len(made),retired_visuals=retired,unchanged_original_actors=len(original),original_gameplay_signatures_unchanged=True,protected_maps=protected_maps,map_before_sha256=hashlib.sha256(backup.read_bytes()).hexdigest(),map_after_sha256=hashlib.sha256(mapfile.read_bytes()).hexdigest(),actors=records)
(OUT/'replacement-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('L3_REUSABLE_ART_OK '+str(len(made)))
