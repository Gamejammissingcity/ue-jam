"""Apply the validated water presentation to the one L3 mechanism fountain."""
import unreal as u,math,json,hashlib,shutil,ast
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainApply';OUT.mkdir(parents=True,exist_ok=True)
BASE='/Game/Art/L3/Fountain';MAP='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze'
ae=u.get_editor_subsystem(u.EditorAssetSubsystem);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();lib=u.MaterialEditingLibrary
assert ed.load_level(MAP)
original=list(sc.get_all_level_actors());by={a.get_actor_label():a for a in original}
assert not any(isinstance(a,u.WML3FountainVisual) for a in original),'Already applied'
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
def snapshot(a):
 p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d();c=a.get_component_by_class(u.StaticMeshComponent)
 return dict(type=a.get_class().get_name(),transform=[p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z],tags=[str(t) for t in a.tags],actor_collision=a.get_actor_enable_collision(),mesh=c.static_mesh.get_path_name() if c and c.static_mesh else None,materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())] if c else [],component_collision=str(c.get_collision_enabled()) if c else None)
before={a.get_actor_label():snapshot(a) for a in original}
(OUT/'before.json').write_text(json.dumps(before,indent=2))
backup=ROOT/'Saved/Backups/L3_BeforeFountainEffects.umap';backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap',backup)
# Reuse only the geometry helper definitions; never execute the prototype builder.
tree=ast.parse((ROOT/'Scripts/BuildL3FountainSample.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['norm','tubes']],type_ignores=[]),'<shared fountain mesh helpers>','exec'))
meshes=OUT/'MeshSources';meshes.mkdir(exist_ok=True)
def radial(a,r,z):return (math.cos(a)*r,math.sin(a)*r,z)
jets=[];upper=[];lower=[];spray=[]
for k in range(4):
 a=k*math.pi/2;jets.append((lambda t,a=a:radial(a,65*t,520+360*t*(1-t)-96*t),2.4))
for k in range(8):
 a=k*math.pi/4
 upper.append((lambda t,a=a:radial(a,100+25*t,424-180*t*t),3))
 lower.append((lambda t,a=a:radial(a,150+115*t,244-210.5*t*t),4))
 for j in range(3):
  b=a+(j-1)*.28
  spray.append((lambda t,a=a,b=b:(math.cos(a)*265+math.cos(b)*25*t,math.sin(a)*265+math.sin(b)*25*t,34.5+60*t*(1-t)),.8))
jet,nj=tubes('SM_L3FountainJets',jets);up,nu=tubes('SM_L3FountainUpperFall',upper);low,nl=tubes('SM_L3FountainLowerFall',lower);sp,ns=tubes('SM_L3FountainSplash',spray,4,8)
def mi(name,parent,params):
 p=BASE+'/Materials/'+name
 m=ae.load_asset(p) if ae.does_asset_exist(p) else tools.create_asset(name,BASE+'/Materials',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 lib.set_material_instance_parent(m,parent)
 for k,v in params.items():lib.set_material_instance_scalar_parameter_value(m,k,v)
 ae.save_loaded_asset(m);return m
flow=u.load_asset('/Game/Art/L3/FountainPrototype/Materials/M_FountainFlow');ring=u.load_asset('/Game/Art/L3/FountainPrototype/Materials/M_ImpactRipple')
flowmi=mi('MI_L3FountainFlow',flow,{'ExposureScale':4096,'WaterRiseCm':0})
lowmi=mi('MI_L3FountainLower',flow,{'ExposureScale':4096,'WaterRiseCm':70})
rings=[mi('MI_L3FountainRipple'+str(i),ring,{'ExposureScale':4096,'Phase':i/3}) for i in range(3)]
pool=mi('MI_L3FountainWater',u.load_asset('/Game/Art/L3/WaterMirrorPrototype/Materials/M_C_StylizedOpaque'),{'ExposureScale':4096,'EdgeIntensity':.025,'RippleContrast':.16})
water=by['FountainWater'];water.get_component_by_class(u.StaticMeshComponent).set_material(0,pool)
a=sc.spawn_actor_from_class(u.WML3FountainVisual,u.Vector(5400,8500,0));a.set_actor_label('L3Art_Fountain_WaterEffects');a.set_folder_path('L3/Art/Mechanisms/Fountain')
a.tags=[u.Name('L3_FountainEffects'),u.Name('NoCollision')]
components={c.get_name():c for c in a.get_components_by_class(u.StaticMeshComponent)}
for name,m,mat in [('Jets',jet,flowmi),('UpperFall',up,flowmi),('LowerFall',low,lowmi),('Splash',sp,flowmi)]:
 c=components[name];c.set_static_mesh(m);c.set_material(0,mat)
for name,z,r in [('UpperPool',423.7,90),('MiddlePool',243.7,140)]:
 c=components[name];c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cylinder'));c.set_material(0,pool);c.set_relative_location(u.Vector(0,0,z),False,False);c.set_relative_scale3d(u.Vector(r/50,r/50,.012))
for tier,r,z,size in [('Base',265,34.5,60),('Middle',125,244.8,38)]:
 for i in range(3):
  c=components[tier+'Ripple'+str(i)];c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,rings[i])
  for k in range(8):
   ang=k*math.pi/4;c.add_instance(u.Transform(location=u.Vector(math.cos(ang)*r,math.sin(ang)*r,z+i*.12),scale=u.Vector(size/100,size/100,1)),False)
# Author full-height preview; runtime derives all heights from the existing progress.
for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
 if c.get_name().startswith('BaseRipple'):c.set_relative_location(u.Vector(0,0,70),False,False)
components['Splash'].set_relative_location(u.Vector(0,0,70),False,False)
after={x.get_actor_label():snapshot(x) for x in original}
changed=[label for label in before if before[label]!=after[label]]
assert changed==['FountainWater'],changed[:8]
assert {k:v for k,v in before['FountainWater'].items() if k!='materials'}=={k:v for k,v in after['FountainWater'].items() if k!='materials'}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
report=dict(fountain_count=1,original_actors=len(original),added_actor=a.get_actor_label(),changed_originals=changed,collision_and_transforms_preserved=True,L1_L2_maps_unchanged=True,ring_instances=48,ring_components=6,shadow_casting=False,body_and_lever_preserved=True,materials=[flowmi.get_path_name(),lowmi.get_path_name(),pool.get_path_name()],triangles=dict(jets=nj,upper=nu,lower=nl,splash=ns),map_sha256=hashlib.sha256((ROOT/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest(),backup=str(backup))
(OUT/'report.json').write_text(json.dumps(report,indent=2));u.log('L3_FOUNTAIN_APPLY_OK')
