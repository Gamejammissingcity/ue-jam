"""Replace static mirror surrounds/checkpoint cosmetics, preserving original gameplay."""
import unreal as u,json,ast,math,re,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/RemainingReuse';O.mkdir(parents=True,exist_ok=True);TAG='L3_RemainingReuse'
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze')
actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag(TAG) for a in actors)
for file,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm'))]:
 tree=ast.parse((R/'Scripts'/file).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),file,'exec'))
warmup=[fullsig(a) for a in actors];before={a.get_name():fullsig(a) for a in actors};instances={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeRemainingReuse.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup)
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').glob('L[12]/*.umap')}
(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False));(O/'instance-counts-before.json').write_text(json.dumps(instances))
labels={a.get_actor_label():a for a in actors};templates={k:labels[v].static_mesh_component for k,v in dict(frame='L3ArchiveInterior_ArchiveReturn_Frame',stone='L3ArchiveInterior_ArchiveReturn_Rim_0',rune='L3ArchiveInterior_ArchiveReturn_Rune',compass='L3ArchiveInterior_CheckpointCompass').items()}
created=[];hidden=[];groups=[]
def add(name,key,x,y,z,tags,size=None,fit=None,yaw=0):
 source=templates[key];m=source.static_mesh;a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(),u.Rotator(yaw=yaw));a.set_actor_label('L3ReuseProps_'+name);a.set_folder_path('L3/Art/RemainingReuse');a.tags=[u.Name(t) for t in tags if t!='L3_SetDress']+[u.Name(TAG)];a.set_actor_enable_collision(False);c=a.static_mesh_component;c.set_static_mesh(m);c.set_collision_profile_name('NoCollision');c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False)
 for i in range(source.get_num_materials()):
  mat=source.get_material(i);assert mat and 'WorldGridMaterial' not in mat.get_path_name();c.set_material(i,mat)
 b=m.get_bounds().box_extent*2
 if size:s=[size[0]/b.x,size[1]/b.y,size[2]/b.z]
 else:k=min(fit[0]/b.x,fit[1]/b.y,fit[2]/b.z);s=[k,k,k]
 a.set_actor_scale3d(u.Vector(*s));o,e=a.get_actor_bounds(False);p=a.get_actor_location();a.set_actor_location(u.Vector(p.x+x-o.x,p.y+y-o.y,p.z+z-o.z+e.z),False,False)
 created.append(dict(object=a.get_name(),label=a.get_actor_label(),mesh=m.get_path_name(),key=key,bottom=z));return a

def retire(a):
 c=a.static_mesh_component;assert c.is_visible();c.set_visibility(False,False);c.set_cast_shadow(False);hidden.append(dict(object=a.get_name(),label=a.get_actor_label()))
# Only visible legacy basins with still-visible pillars qualify. Water components remain untouched.
for a in actors:
 label=a.get_actor_label()
 if not label.startswith('L3Art_') or not label.endswith('_Basin') or not isinstance(a,u.StaticMeshActor) or not a.static_mesh_component.is_visible():continue
 name=label[len('L3Art_'):-len('_Basin')];pillar=labels.get('L3Art_'+name+'_Pillar-1')
 if not pillar or not pillar.static_mesh_component.is_visible():continue
 p=a.get_actor_location();o,e=a.get_actor_bounds(False);z=o.z-e.z;tags=[str(t) for t in a.tags]
 frame=add(name+'_Frame','frame',p.x,p.y,z,tags,fit=(325,100,355));fo,fe=frame.get_actor_bounds(False)
 for i in range(12):
  angle=2*math.pi*i/12;add(name+'_Rim_'+str(i),'stone',p.x+110*math.cos(angle),p.y+110*math.sin(angle),z,tags,size=(27,65,30),yaw=angle*180/math.pi)
 add(name+'_Rune','rune',p.x,p.y-60,fo.z+fe.z-35,tags,fit=(28,70,85),yaw=-90)
 for suffix in ['Basin','Pillar-1','Pillar1','Rune-1','Rune1','Lintel']:retire(labels['L3Art_'+name+'_'+suffix])
 groups.append(dict(name=name,center=[p.x,p.y,z],world='Memory' if 'Memory' in tags else 'Reality'))
assert len(groups)==14,len(groups)
cps={}
for a in actors:
 match=re.fullmatch(r'L3Art_(CP\d+)_Corner(-?100)(-?100)',a.get_actor_label())
 if not match or not a.static_mesh_component.is_visible():continue
 p=a.get_actor_location();key=(match[1],p.x-int(match[2]),p.y-int(match[3]),p.z-8);cps.setdefault(key,[]).append(a)
for i,((name,x,y,z),corners) in enumerate(cps.items()):
 assert len(corners)==4;tags=[str(t) for t in corners[0].tags];add(name+'_'+str(i)+'_Compass','compass',x,y,z+2,tags,fit=(180,180,20))
 for a in corners:retire(a)
assert len(cps)==8 and len(hidden)==116
diff=[dict(label=a.get_actor_label(),before=before[a.get_name()],after=fullsig(a)) for a in actors if norm(fullsig(a))!=norm(before[a.get_name()])];(O/'differences.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2));assert not diff,[(d['label']) for d in diff[:8]]
assert instances=={a.get_name()+':'+c.get_name():c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent)}
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items())
assert ed.save_current_level()
(O/'report.json').write_text(json.dumps(dict(original_actors=len(actors),new_actors=len(created),actors=created,hidden=hidden,mirror_groups=groups,checkpoints=[list(k) for k in cps],original_gameplay_and_collision_unchanged=True,existing_instances_unchanged=True,protected_maps=protected,backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2));u.log('REMAINING_REUSE_APPLY_OK')
