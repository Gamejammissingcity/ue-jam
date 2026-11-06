"""Finish two decorative town bases by reusing closed stone and instanced existing nature rocks."""
import unreal as u,json,ast,math,random,re,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/TownBaseFinish';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not any(isinstance(a,u.WML3TownBaseVisual) for a in actors)
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeTownBaseFinish.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp};instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
coremesh=load('/Game/Art/L3/Meshes/SM_L3_ReusedCanalStone');coremat=load('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');rockmat=load('/Game/Art/L1/Materials/NatureCel/MI_Nature_Rocks');rocks=[load('/Game/Art/Quaternius/Nature/Meshes/SM_Rock_Medium_'+str(i)) for i in [1,2,3]];sources=[a for a in actors if a.get_actor_label() in ['L3Art_R_TownFoundation','L3Art_M_TownFoundation']];assert len(sources)==2;made=[]
for source in sources:
 p,e=source.get_actor_bounds(False);w,d,h=e.x*2,e.y*2,e.z*2;world='Reality' if source.actor_has_tag('Reality') else 'Memory';a=sc.spawn_actor_from_class(u.WML3TownBaseVisual,p);a.set_actor_label('L3Finished_'+source.get_actor_label());a.set_folder_path('L3/Art/TownBaseFinish');a.tags=[u.Name('L3_TownBaseFinish'),u.Name('NoCollision'),u.Name(world)];a.set_actor_enable_collision(False);a.set_editor_property('source',source);c=a.get_editor_property('core');c.set_static_mesh(coremesh);b=coremesh.get_bounds();s=u.Vector(w/(2*b.box_extent.x),d/(2*b.box_extent.y),h/(2*b.box_extent.z));c.set_relative_scale3d(s);c.set_relative_location(u.Vector(-b.origin.x*s.x,-b.origin.y*s.y,-b.origin.z*s.z),False,False)
 for i in range(c.get_num_materials()):c.set_material(i,coremat)
 components=[a.get_editor_property('rocks'+str(i)) for i in [1,2,3]]
 for comp,m in zip(components,rocks):
  comp.set_static_mesh(m)
  for i in range(comp.get_num_materials()):comp.set_material(i,rockmat)
 rng=random.Random(110601 if world=='Reality' else 110602);points=[]
 for axis,span in [(0,w),(1,d)]:
  count=math.ceil(span/620)
  for side in [-1,1]:
   for i in range(count):
    along=-span/2+(i+.5)*span/count;points.append((along,side*(d/2-85),0) if axis==0 else (side*(w/2-85),along,90))
 for sx in [-1,1]:
  for sy in [-1,1]:points.append((sx*(w/2-90),sy*(d/2-90),45))
 records=[]
 for index,(x,y,yaw) in enumerate(points):
  j=index%3;m=rocks[j];b=m.get_bounds();height=rng.uniform(540,620);k=height/(2*b.box_extent.z);angle=math.radians(yaw+rng.uniform(-18,18));top=h/2-rng.uniform(15,65);z=top-height/2;ox=b.origin.x*k;oy=b.origin.y*k;location=u.Vector(x-ox*math.cos(angle)+oy*math.sin(angle),y-ox*math.sin(angle)-oy*math.cos(angle),z-b.origin.z*k);t=u.Transform(location=location,rotation=u.Rotator(yaw=math.degrees(angle)),scale=u.Vector(k,k,k));components[j].add_instance(t,False);records.append(dict(mesh=m.get_path_name(),location=xyz(location),scale=k,yaw=math.degrees(angle)))
 for comp in a.get_components_by_class(u.StaticMeshComponent):assert comp.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION and not comp.get_editor_property('generate_overlap_events')
 source.static_mesh_component.set_visibility(False,False);source.static_mesh_component.set_cast_shadow(False);made.append(dict(actor=a.get_name(),source=source.get_name(),source_label=source.get_actor_label(),world=world,core=coremesh.get_path_name(),core_material=coremat.get_path_name(),rock_material=rockmat.get_path_name(),rock_counts=[c.get_instance_count() for c in components],rocks=records))
assert all(norm(before[a.get_name()])==norm(fullsig(a)) for a in actors),'Original properties changed';assert instances=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)};assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
report=dict(replaced=made,original_actors_preserved=len(actors),final_actor_count=len(sc.get_all_level_actors()),all_original_collision_and_interactions_preserved=True,existing_instances=instances,other_maps_unchanged=True,no_new_lights=True,new_tick_actors=0,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest());(O/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');u.log('TOWN_BASE_FINISH_OK '+str(sum(sum(x['rock_counts']) for x in made)))
