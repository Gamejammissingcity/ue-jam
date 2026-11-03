"""Add varied, route-aware mixed forest to the L1 art test, retaining all prior actors."""
import collections
import hashlib
import json
import math
import random
import shutil
import sys
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve();sys.path.insert(0,str(ROOT/'Scripts'))
from L1WaterwheelTerrainProfile import BOUNDS, height as garden_height
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def river(distance,side):
    t=max(0,(distance-3050)/4800)
    center=2200*t*t if distance<7850 else 2200+8500*smooth((distance-7850)/22000)+2200*smooth((distance-28000)/12000)
    return side*center,400+650*smooth((distance-7850)/23000)
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/MixedForest';OUT.mkdir(parents=True,exist_ok=True)
DEST='/Game/Art/L1/Materials/MixedForest'
MESH='/Game/Art/Quaternius/Nature/Meshes'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
lib=unreal.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
original=list(scene.get_all_level_actors())
assert not any(a.actor_has_tag('L1MixedForest') for a in original),'Already applied; inspect before repeating.'
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
formal_hash=hashlib.sha256(formal.read_bytes()).hexdigest()
assert formal_hash=='62a02a05a4c4d2e57af0cf000ffc65c5938e30a667f7bb84ed454ed638e2b6d6'
config_hash=hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()
backup=OUT/'L1_ArtIntegration.before.umap'
if backup.exists():
    assert hashlib.sha256(backup.read_bytes()).hexdigest()==hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap').read_bytes()).hexdigest(),'Map changed since backup; inspect before retry.'
else:shutil.copy2(ROOT/'Content/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration.umap',backup)
def signature(a):
    c=a.get_component_by_class(unreal.StaticMeshComponent);p=a.get_actor_location();q=a.get_actor_rotation();s=a.get_actor_scale3d()
    return dict(position=[p.x,p.y,p.z],rotation=[q.pitch,q.yaw,q.roll],scale=[s.x,s.y,s.z],
        collision=a.get_actor_enable_collision(),tags=[str(t) for t in a.tags],hidden=a.get_editor_property('hidden'),
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',visible=c.get_editor_property('visible') if c else None,
        collision_mode=str(c.get_collision_enabled()) if c else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else [])
before={a.get_name():signature(a) for a in original}
(OUT/'original-actors.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')

# Import the supplied pack's additional silhouettes without touching existing source meshes.
names=['Pine_'+str(i) for i in range(1,6)]+['TwistedTree_'+str(i) for i in range(1,4)]
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False
opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;opt.automated_import_should_detect_type=False
opt.import_materials=False;opt.import_textures=False;opt.static_mesh_import_data.combine_meshes=True
opt.static_mesh_import_data.auto_generate_collision=False
tasks=[]
for name in names:
    if assets.does_asset_exist(MESH+'/SM_'+name):continue
    t=unreal.AssetImportTask();t.filename=str(ROOT/'SourceArt/Quaternius/StylizedNatureMegaKit/Standard/FBX'/(name+'.fbx'))
    t.destination_path=MESH;t.destination_name='SM_'+name;t.automated=True;t.save=True;t.options=opt;tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
texpath='/Game/Art/Quaternius/Nature/Textures/T_Leaf_Pine_C'
if not assets.does_asset_exist(texpath):
    t=unreal.AssetImportTask();t.filename=str(ROOT/'SourceArt/Quaternius/StylizedNatureMegaKit/Standard/Textures/Leaf_Pine_C.png')
    t.destination_path='/Game/Art/Quaternius/Nature/Textures';t.destination_name='T_Leaf_Pine_C';t.automated=True;t.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
pine_texture=unreal.load_asset(texpath);assert pine_texture
palette={
    'Forest':[(.25,.40,.09),(.13,.27,.055),(.045,.13,.035)],
    'Pine':[(.18,.33,.095),(.085,.215,.055),(.030,.10,.035)],
    'Olive':[(.34,.43,.095),(.19,.29,.055),(.075,.15,.035)],
    'Cool':[(.23,.37,.19),(.105,.255,.13),(.045,.135,.075)],
    'Gold':[(.56,.43,.12),(.34,.255,.075),(.155,.135,.045)]}
leaf_materials={}
for kind in ['Common','Pine','Twisted']:
    source='/Game/Art/L1/Materials/NatureCel/MI_Nature_Leaves_'+('TwistedTree' if kind=='Twisted' else 'NormalTree')
    for name,colors in palette.items():
        path=DEST+'/MI_'+kind+'_'+name
        mi=unreal.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset(source,path)
        for key,col in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(mi,key,unreal.LinearColor(*col,1))
        for key,val in dict(ToneCount=3,TextureColorStrength=0,TextureDetailStrength=0,PaintPatchStrength=.06,PaintScaleCm=180,
                            PaintBreakup=.22,CanopyNormalBlend=.16 if kind=='Pine' else .35,DarkThreshold=.46,LightThreshold=.76,EdgeSoftness=.018).items():
            lib.set_material_instance_scalar_parameter_value(mi,key,val)
        if kind=='Pine':lib.set_material_instance_texture_parameter_value(mi,'PaintTexture',pine_texture)
        lib.update_material_instance(mi);assert assets.save_loaded_asset(mi);leaf_materials[kind,name]=mi
bark={kind:unreal.load_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree') for kind in ['Common','Pine']}
twisted_texpath='/Game/Art/Quaternius/Nature/Textures/T_Bark_TwistedTree'
if not assets.does_asset_exist(twisted_texpath):
    t=unreal.AssetImportTask();t.filename=str(ROOT/'SourceArt/Quaternius/StylizedNatureMegaKit/Standard/Textures/Bark_TwistedTree.png')
    t.destination_path='/Game/Art/Quaternius/Nature/Textures';t.destination_name='T_Bark_TwistedTree';t.automated=True;t.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
twisted_path=DEST+'/MI_Bark_Twisted'
twisted_bark=unreal.load_asset(twisted_path) if assets.does_asset_exist(twisted_path) else assets.duplicate_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree',twisted_path)
lib.set_material_instance_texture_parameter_value(twisted_bark,'PaintTexture',unreal.load_asset(twisted_texpath))
lib.update_material_instance(twisted_bark);assert assets.save_loaded_asset(twisted_bark)
bark['Twisted']=twisted_bark
assert all(bark.values())
meshes={n:unreal.load_asset(MESH+'/SM_'+n) for n in names+['CommonTree_'+str(i) for i in range(1,6)]}
assert all(meshes.values())
director=next(a for a in original if isinstance(a,unreal.WMDirector))
points=[(s.get_editor_property('position').x,s.get_editor_property('position').y) for s in director.get_editor_property('test_route')]
nodes=[a.get_actor_location() for a in original if isinstance(a,unreal.WMNode)]
def segment_distance(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1];q=dx*dx+dy*dy
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/q)) if q else 0
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
def route_distance(x,y):
    return min(segment_distance(x,y,a,b) for a,b in zip(points,points[1:]))
def ground(x,y):
    if BOUNDS[0]<=x<=BOUNDS[2] and BOUNDS[1]<=y<=BOUNDS[3]:return garden_height(x,y)
    d=abs(y)
    if d<2250:return 0
    center,width=river(d,1 if y>0 else -1);offset=abs(x-center)-width
    rise=smooth((d-7000)/24000);bank=1 if x>center else -1
    hills=110+140*math.sin(d/6100+bank)+80*math.sin(d/2300+bank*.7)
    z=-5+rise*smooth(offset/8000)*hills+rise*550*smooth(offset/15000)
    z+=rise*40*math.sin(x/2200+d/5700)*smooth(offset/900)
    return max(0,z) if abs(x)>3050 and d<7000 else z
def safe(x,y,radius):
    if route_distance(x,y)<radius+200:return False
    if any(math.hypot(x-p.x,y-p.y)<radius+280 for p in nodes):return False
    if abs(y)<2250 and abs(x)<650+radius:return False
    if abs(y)>2200:
        cx,w=river(abs(y),1 if y>0 else -1)
        if abs(x-cx)<max(w+radius+200,1350):return False
    if 700<x<2450 and 950<y<2300:return False
    if 750<x<1850 and -1800<y<250:return False
    return True

rng=random.Random(11022026)
trees=[];understory=[];positions=[];made=[]
def plant(name,x,y,height_cm,kind,color,category):
    mesh=meshes.get(name) or unreal.load_asset(MESH+'/SM_'+name);assert mesh,name
    b=mesh.get_bounds();k=height_cm/(2*b.box_extent.z)
    a=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x,y,ground(x,y)-(b.origin.z-b.box_extent.z)*k-2),unreal.Rotator(yaw=rng.uniform(-180,180)))
    a.set_actor_label('MixedForest_%s_%s_%03d'%(category,name,len(made)))
    a.set_folder_path('L1_ArtTest/20_MixedForest/'+category)
    a.tags=[unreal.Name('L1MixedForest'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')]
    a.set_actor_scale3d(unreal.Vector(k,k,k*rng.uniform(.95,1.05)))
    # Re-align the lowest bound after scale variation, so roots sit on the surface.
    c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh)
    o,e=a.get_actor_bounds(False);p=a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x,p.y,p.z+ground(x,y)-(o.z-e.z)-2),False,False)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
    c.set_cast_shadow(category=='Near' and math.hypot(x,y)<5000)
    for i,slot in enumerate(mesh.static_materials):
        key=str(slot.get_editor_property('imported_material_slot_name'))
        if category=='Understory':
            material=unreal.load_asset('/Game/Art/L1/Materials/NatureCel/MI_Nature_'+key)
        else:material=bark[kind] if key.startswith('Bark') else leaf_materials[kind,color]
        assert material,(name,key);c.set_material(i,material)
    made.append(a)
    return dict(actor=a.get_name(),label=a.get_actor_label(),mesh=name,kind=kind,color=color,category=category,position=[x,y,ground(x,y)],height_cm=height_cm,route_clearance_cm=route_distance(x,y))

groups=[('Near',x,y,550,8) for x,y in [(2900,-1700),(2950,150),(3000,2100),(-2750,-900),(-2900,1450),(-1850,3250),(2100,3300),(-1750,-3400),(2100,-3200)]]
for side in [-1,1]:
    for d in [4800,7200,10500,14500,19500]:
        cx,w=river(d,side)
        for bank in [-1,1]:groups.append(('Middle',cx+bank*(2000+d*.15),side*d,850 if d<10000 else 1450,9))
    for d in [23000,28500,33000]:
        cx,w=river(d,side)
        for bank in [-1,1]:groups.append(('Far',cx+bank*(2200+d*.12),side*d,1900,7))
for index,(category,cx,cy,spread,count) in enumerate(groups):
    groupcolor=['Forest','Pine','Olive','Cool','Forest','Olive','Gold'][index%7]
    for j in range(count):
        x=cx+rng.uniform(-spread,spread);y=cy+rng.uniform(-spread,spread)
        selector=rng.random();kind='Pine' if selector<.48 else ('Twisted' if selector<.70 else 'Common')
        height_cm=rng.uniform(1050,1900) if kind=='Pine' else rng.uniform(850,1500)
        if category=='Far':height_cm*=rng.uniform(1.05,1.35)
        meshname=('Pine_'+str(rng.randint(1,5)) if kind=='Pine' else ('TwistedTree_'+str(rng.randint(1,3)) if kind=='Twisted' else 'CommonTree_'+str(rng.randint(1,5))))
        b=meshes[meshname].get_bounds();radius=max(b.box_extent.x,b.box_extent.y)*height_cm/(2*b.box_extent.z)
        if not safe(x,y,radius):continue
        if any(math.hypot(x-px,y-py)<(260 if category=='Near' else 400) for px,py in positions):continue
        # Each grove has a coherent palette; pines remain mainly deep green.
        color=('Pine' if kind=='Pine' else groupcolor)
        rec=plant(meshname,x,y,height_cm,kind,color,category);trees.append(rec);positions.append((x,y))
        if category=='Near' and j%2==0:
            for k2 in range(4):
                angle=rng.uniform(0,math.tau);r=rng.uniform(150,340);px=x+math.cos(angle)*r;py=y+math.sin(angle)*r
                if not safe(px,py,90):continue
                model=['Fern_1','Plant_7','Bush_Common','Grass_Common_Tall'][k2]
                understory.append(plant(model,px,py,rng.uniform(55,110),'Understory','Forest','Understory'))
assert len(trees)>=180,len(trees)
diff=[a.get_actor_label() for a in original if signature(a)!=before[a.get_name()]]
assert not diff,str(diff)
assert all(not a.get_actor_enable_collision() and a.get_component_by_class(unreal.StaticMeshComponent).get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for a in made)
assert ed.save_current_level()
assert hashlib.sha256(formal.read_bytes()).hexdigest()==formal_hash
assert hashlib.sha256((ROOT/'Config/DefaultEngine.ini').read_bytes()).hexdigest()==config_hash
report=dict(trees=trees,understory=understory,new_trees=len(trees),new_understory=len(understory),original_actor_count=len(original),
    original_actor_changes=diff,formal_sha256=formal_hash,formal_unchanged=True,startup_config_unchanged=True,
    counts_by_kind=dict(collections.Counter(r['kind'] for r in trees)),counts_by_distance=dict(collections.Counter(r['category'] for r in trees)),
    counts_by_mesh=dict(collections.Counter(r['mesh'] for r in trees)),all_new_collision_disabled=True,seed=11022026)
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
unreal.log('L1_MIXED_FOREST_OK '+str(len(trees))+' trees '+str(len(understory))+' understory')
