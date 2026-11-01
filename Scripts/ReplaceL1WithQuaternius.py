import unreal,json,hashlib,math
from pathlib import Path
r=Path(unreal.Paths.project_dir()).resolve();src=r/'SourceArt/Quaternius/StylizedNatureMegaKit';e=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);s=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);assert e.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration');actors=list(s.get_all_level_actors());assert not any(a.actor_has_tag('QuaterniusReplacement') for a in actors),'Already replaced'
def sig(a):
 v=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d();c=a.get_component_by_class(unreal.StaticMeshComponent);return [v.x,v.y,v.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z,str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]
protected={a.get_name():sig(a) for a in actors if a.actor_has_tag('GameplayCollisionProxy') or isinstance(a,unreal.WMNode) or isinstance(a,unreal.PlayerStart)};f=r/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap';h=hashlib.sha256(f.read_bytes()).hexdigest();bylabel={a.get_actor_label():a for a in actors};report=[];made=[]
def visible(a):
 c=a.get_component_by_class(unreal.StaticMeshComponent);return c and c.get_editor_property('visible') and not a.get_editor_property('hidden')
def hide(a):
 a.get_component_by_class(unreal.StaticMeshComponent).set_visibility(False,False);a.set_actor_hidden_in_game(True)
def spawn(meshname,center,extent,olds,category,uniform=False):
 mesh=unreal.load_asset('/Game/Art/Quaternius/Nature/Meshes/SM_'+meshname);b=mesh.get_bounds();ox,oy,oz=b.origin.x,b.origin.y,b.origin.z;ex,ey,ez=b.box_extent.x,b.box_extent.y,b.box_extent.z
 if uniform:
  k=min(extent[2]/ez,extent[0]/ex*1.2,extent[1]/ey*1.2);scale=(k,k,k);loc=(center[0]-ox*k,center[1]-oy*k,center[2]-extent[2]-(oz-ez)*k)
 else:
  scale=(extent[0]/ex,extent[1]/ey,extent[2]/ez);loc=tuple(center[i]-[ox,oy,oz][i]*scale[i] for i in range(3))
 a=s.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc));a.set_actor_label('QN_'+category+'_'+str(len(made)+1));a.set_folder_path('L1_ArtTest/14_Quaternius/'+category);c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh);c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False);a.set_actor_scale3d(unreal.Vector(*scale));a.tags=[unreal.Name('QuaterniusReplacement'),unreal.Name('VisualOnly'),unreal.Name('NoCollision')];made.append(a)
 for old in olds:hide(old)
 report.append(dict(actor=a.get_name(),category=category,mesh=meshname,replaced=[x.get_actor_label() for x in olds],scale=scale))
for a in actors:
 label=a.get_actor_label()
 if not visible(a):continue
 pair=None
 for crown,trunk in [('ShoreSample_Crown','ShoreSample_Trunk'),('Background_ForestCrown','Background_ForestTrunk'),('NaturalBoundary_Crown','NaturalBoundary_Trunk'),('RiverExtension_Crown','RiverExtension_Trunk')]:
  if label.startswith(crown):
   suffix=label[len(crown):]
   if crown=='ShoreSample_Crown':
    if not suffix.endswith('_0'):continue
    index=suffix.split('_')[0];pair=bylabel.get(trunk+index);parts=[x for l,x in bylabel.items() if l.startswith(crown+index+'_')]
   else:pair=bylabel.get(trunk+suffix);parts=[a]
   break
 if pair and visible(pair):
  olds=[pair]+parts;boxes=[x.get_actor_bounds(False) for x in olds];lo=[min(getattr(o,axis)-getattr(ex,axis) for o,ex in boxes) for axis in ['x','y','z']];hi=[max(getattr(o,axis)+getattr(ex,axis) for o,ex in boxes) for axis in ['x','y','z']];center=[(lo[i]+hi[i])/2 for i in range(3)];ext=[(hi[i]-lo[i])/2 for i in range(3)];spawn('CommonTree_'+str(len(made)%5+1),center,ext,olds,'Trees',True)
for a in actors:
 if not visible(a):continue
 label=a.get_actor_label();cat=None;name=None
 if label.startswith(('NaturalBoundary_Rock','ShoreSample_BankStone','TerrainRelief_RockOutcrop')) or (label.startswith('BlockedEdge_') and 'Rock' in label):cat='Rocks';name='Rock_Medium_'+str(len(made)%3+1)
 elif label.startswith(('ShoreSample_Shrub','NaturalBoundary_Shrub','TerrainRelief_InnShrub')) or (label.startswith('BlockedEdge_') and 'Thicket' in label):cat='Bushes';name='Bush_Common_Flowers' if len(made)%7==0 else 'Bush_Common'
 elif label.startswith('ShoreSample_GrassTuft'):cat='Plants';name=['Grass_Common_Short','Grass_Common_Tall','Fern_1','Plant_1'][len(made)%4]
 if cat:
  o,ex=a.get_actor_bounds(False);spawn(name,[o.x,o.y,o.z],[ex.x,ex.y,ex.z],[a],cat)
assert all(sig(a)==protected[a.get_name()] for a in actors if a.get_name() in protected);assert all(not a.get_actor_enable_collision() and a.get_component_by_class(unreal.StaticMeshComponent).get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION for a in made)
assert e.save_current_level();assert hashlib.sha256(f.read_bytes()).hexdigest()==h
(src/'replacement-report.json').write_text(json.dumps(dict(replacements=report,counts={c:sum(x['category']==c for x in report) for c in ['Trees','Rocks','Bushes','Plants']},protected_actors=len(protected),formal_unchanged=True),ensure_ascii=False,indent=2),encoding='utf-8');unreal.log('QUATERNIUS_REPLACE_OK '+str(len(made)))
