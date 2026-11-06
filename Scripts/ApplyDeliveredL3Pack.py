"""Apply delivered L3 art as cosmetics. Never replace gameplay sources or their colliders."""
import unreal as u,json,ast,re,math,hashlib,shutil
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/DeliveredPack20261106';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());assert not any(a.actor_has_tag('L3_DeliveredPack') for a in actors)
for script,names in [('ApplyL3ReusableArt.py',('xyz','sig','load')),('ApplyL3ArchiveInterior.py',('fullsig','norm')),('ApplyL3L1TreePalette.py',('instances_snapshot',))]:
 tree=ast.parse((R/'Scripts'/script).read_text('utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[]),script,'exec'))
for a in actors:fullsig(a)
before={a.get_name():fullsig(a) for a in actors};layout=instances_snapshot(actors);(O/'protected-before.json').write_text(json.dumps(before,ensure_ascii=False),encoding='utf8');(O/'instance-layout-before.json').write_text(json.dumps(layout));mp=R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap';backup=R/'Saved/Backups/L3_BeforeDeliveredPack.umap';assert not backup.exists() or backup.read_bytes()==mp.read_bytes();shutil.copy2(mp,backup);protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'Content/WaterMirrorTown/Levels').rglob('*.umap') if p!=mp}
labels={a.get_actor_label():a for a in actors};data=json.loads((O/'import-report.json').read_text('utf8'));mats=json.loads((O/'materials.json').read_text());fx=json.loads((O/'fx-layout.json').read_text());rows=data['meshes'];allowed=set();retired=[];created=[];wells=[];gear=[]
def setup(c,mesh,material):
 c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_editor_property('generate_overlap_events',False);c.set_cast_shadow(False)
 for i in range(c.get_num_materials()):c.set_material(i,material)
def retire(a):
 for c in a.get_components_by_class(u.StaticMeshComponent):
  if c.is_visible():c.set_visibility(False,False);c.set_cast_shadow(False)
 retired.append(a.get_actor_label())
def make(label,mesh,material,position,scale,world):
 a=sc.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*position));a.set_actor_label('L3Delivered_'+label);a.set_folder_path('L3/Art/DeliveredPack');a.tags=[u.Name('L3_DeliveredPack'),u.Name('NoCollision'),u.Name(world)];a.set_actor_enable_collision(False);setup(a.static_mesh_component,mesh,material);a.set_actor_scale3d(u.Vector(*scale));created.append(a.get_name());return a
# Fountain shell: its authored two bowls replace the provisional stone blocks and discs.
row=next(r for r in rows if r['kind']=='Fountain');mesh=load(row['path']);b=mesh.get_bounds();s=fx['body_scale'];body=make('Fountain',mesh,load(mats['Fountain']),(5400-b.origin.x*s[0],8500-b.origin.y*s[1],-(b.origin.z-b.box_extent.z)*s[2]),s,'Reality')
for a in actors:
 label=a.get_actor_label()
 if label.startswith('L3CloudRepair_L3Art_Fountain_') or label in ['L3Art_Fountain_BasinLiner','L3Art_Fountain_Nozzle']:retire(a)
retire(labels['FountainWater'])
waterfx=labels['L3Art_Fountain_WaterEffects'];allowed.add(waterfx.get_name());components={c.get_name():c for c in waterfx.get_components_by_class(u.StaticMeshComponent)};pool=load('/Game/Art/L3/Fountain/Materials/MI_L3FountainWater');flow=load('/Game/Art/L3/Fountain/Materials/MI_L3FountainFlow');lower=load('/Game/Art/L3/Fountain/Materials/MI_L3FountainLower')
for name,path in fx['meshes'].items():setup(components[name],load(path),lower if name=='LowerFall' else flow)
cx,cy=fx['tier_center'];upper=fx['upper_water_z'];middle=fx['middle_water_z']
for name,z,r in [('UpperPool',upper,40),('MiddlePool',middle,110),('BaseWaterSurface',92.5,350)]:
 c=components[name];setup(c,load('/Engine/BasicShapes/Cylinder'),pool);c.set_relative_location(u.Vector(cx if name!='BaseWaterSurface' else 0,cy if name!='BaseWaterSurface' else 0,z),False,False);c.set_relative_scale3d(u.Vector(r/50,r/50,.012));c.set_visibility(True,False)
for p,v in dict(base_water_low_z=22.5,base_water_radius_low=180.,base_water_radius_full=350.).items():waterfx.set_editor_property(p,v)
for tier,r,z,size in [('Base',265,24.5,60),('Middle',100,middle+1.3,38)]:
 for i in range(3):
  c=components[tier+'Ripple'+str(i)];c.clear_instances()
  for k in range(8):
   angle=k*math.pi/4;c.add_instance(u.Transform(location=u.Vector((cx if tier=='Middle' else 0)+math.cos(angle)*r,(cy if tier=='Middle' else 0)+math.sin(angle)*r,z+i*.12),scale=u.Vector(size/100,size/100,1)),False)
  c.set_relative_location(u.Vector(0,0,70 if tier=='Base' else 0),False,False)
components['Splash'].set_relative_location(u.Vector(0,0,70),False,False)
# Assemble the switch from the optimised body, housing, handle, and sign. Exclude the duplicate source shell.
parts=[r for r in rows if r['kind']=='Switch' and not r['combined']];selected=dict(base=next(r for r in parts if 'Retopo_' in r['path']),housing=next(r for r in parts if 'SwitchMain.' in r['path']),handle=next(r for r in parts if 'SwitchHandle.' in r['path']),sign=next(r for r in parts if r['slots'][0]['name']=='SIGN'))
lo=[min(r['origin'][j]-r['size'][j]/2 for r in selected.values()) for j in range(3)];hi=[max(r['origin'][j]+r['size'][j]/2 for r in selected.values()) for j in range(3)];k=250/(hi[2]-lo[2]);center=[(lo[j]+hi[j])/2 for j in range(3)];switch=sc.spawn_actor_from_class(u.WML3DeliveredSwitch,u.Vector(4900-center[0]*k,8120-center[1]*k,125-center[2]*k));switch.set_actor_label('L3Delivered_FountainSwitch');switch.set_folder_path('L3/Art/DeliveredPack');switch.tags=[u.Name('L3_DeliveredPack'),u.Name('NoCollision'),u.Name('Reality')];switch.set_actor_enable_collision(False);switch.set_actor_scale3d(u.Vector(k,k,k));created.append(switch.get_name())
for name,row in selected.items():setup(switch.get_editor_property(name),load(row['path']),load(mats['SwitchSigns' if name=='sign' else 'SwitchBody']))
pivot=u.Vector(.015257,8.5,2.483257);switch.get_editor_property('handle_pivot').set_relative_location(pivot,False,False);switch.get_editor_property('handle').set_relative_location(pivot*-1,False,False)
for a in actors:
 if a.get_actor_label().startswith('L3CloudRepair_L3Art_Lever_'):retire(a)
# Raise only the cosmetic lever label to keep it above the new console.
oldtext=labels['L3_Sign_FountainLever'];board=labels.get('L3Signs_'+oldtext.get_name()+'_Board')
for a in [oldtext,board]:
 if a:allowed.add(a.get_name());a.set_actor_location(a.get_actor_location()+u.Vector(0,0,30),False,False)
# All sixteen mirror wells retain their original node positions and gate conditions.
wellrow=next(r for r in rows if r['kind']=='Well' and '_Well.' in r['path']);wellmesh=load(wellrow['path']);wood=load('/Game/Art/L1/Materials/NatureCel/MI_Nature_Bark_NormalTree');mirrorrecords=[r for r in json.loads((R/'SourceArt/L3/VisualLayout/apply-report.json').read_text('utf8'))['/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze']['changes'] if r.get('kind')=='mirror'];assert len(mirrorrecords)==16
for info in mirrorrecords:
 ident=info['id'];water=labels['L3Art_'+ident+'_Water'];p=water.get_actor_location();ground=p.z-26;world='Reality' if water.actor_has_tag('Reality') else 'Memory';make('Well_'+ident,wellmesh,wood,(p.x,p.y,ground+.36),(1.3,1.3,1.3),world)
 prefix='L3ArchiveInterior_'+ident if ident in ['ArchiveReturn','M9'] else 'L3ReuseProps_'+ident
 for a in actors:
  if a.get_actor_label()==prefix+'_Frame' or a.get_actor_label().startswith(prefix+'_Rim_'):retire(a)
 allowed.add(water.get_name());scale=water.get_actor_scale3d();water.set_actor_scale3d(u.Vector(1.1,1.1,scale.z));water.set_actor_location(u.Vector(p.x,p.y,ground+97),False,False)
 rune=labels[prefix+'_Rune'];o,e=rune.get_actor_bounds(False);allowed.add(rune.get_name());rune.set_actor_location(rune.get_actor_location()+u.Vector(p.x+100,p.y-30,ground+180)-o,False,False)
 board=labels[info['nameplate']];o,e=board.get_actor_bounds(False);delta=u.Vector(p.x,p.y-83,ground+244)-o;allowed.add(board.get_name());board.set_actor_location(board.get_actor_location()+delta,False,False)
 text=labels.get('L3ArchiveInterior_Text_'+ident) if ident in ['ArchiveReturn','M9'] else labels.get('L3_Sign_'+ident)
 if text:allowed.add(text.get_name());text.set_actor_location(text.get_actor_location()+delta,False,False)
 wells.append(dict(id=ident,world=world,water_actor=water.get_name(),water_center=xyz(water.get_actor_location()),visual_xy_unchanged=True))
# The so-called stair FBX contains a clockwork chassis and side rails, not treads.
clockmesh=load(next(r['path'] for r in rows if r['kind']=='Stairs' and 'Mesh188.' in r['path']));copper=load('/Game/Art/L2/MechanismSamples/M_AgedCopper')
for letter in ['A','B']:
 a=labels['L3CloudRepair_L3Art_Stair'+letter+'_Bearing'];source=a.get_editor_property('source');p=source.get_actor_location();o,e=source.get_actor_bounds(False);c=a.get_editor_property('display');setup(c,clockmesh,copper);rotation=u.Rotator(pitch=90);bounds=clockmesh.get_bounds();k=620/(2*bounds.box_extent.z);rotorigin=u.MathLibrary.transform_location(u.Transform(rotation=rotation,scale=u.Vector(k,k,k)),bounds.origin);height=2*bounds.box_extent.x*k;center=u.Vector(p.x,p.y,o.z+e.z-height/2);a.set_actor_location(p,False,False);a.set_actor_rotation(u.Rotator(),False);a.set_editor_property('offset',u.Vector());c.set_relative_rotation(rotation,False,False);c.set_relative_scale3d(u.Vector(k,k,k));c.set_relative_location(center-p-rotorigin,False,False);allowed.add(a.get_name());gear.append(a.get_name())
 for suffix in ['-360','360']:retire(labels['L3CloudRepair_L3Art_Stair'+letter+'_GearHub'+suffix])
assert len(created)==18 and len(wells)==16 and len(gear)==2
# Protect every gameplay source, including the hidden colliders. Only listed cosmetic transforms may differ.
physical=[a for a in actors if isinstance(a,(u.WML3Block,u.WML3Point,u.WML2CloudPiece,u.WMDirector,u.WML3MazeDirector))];assert not ({a.get_name() for a in physical}&allowed)
assert all(norm(fullsig(a))==norm(before[a.get_name()]) for a in actors if a.get_name() not in allowed),'Unlisted original change'
afterlayout=instances_snapshot(actors)
for key,row in layout.items():
 if key.startswith(waterfx.get_name()+':'):assert afterlayout[key]['count']==row['count']
 else:assert afterlayout[key]==row,key
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in protected.items());assert ed.save_current_level()
(O/'apply-report.json').write_text(json.dumps(dict(created=created,well_replacements=wells,clockwork_replacements=gear,retired_visuals=sorted(set(retired)),allowed_cosmetic_changes=sorted(allowed),original_actor_count=len(actors),final_actor_count=len(sc.get_all_level_actors()),all_gameplay_sources_preserved=True,vegetation_and_ground_unchanged=True,cloud_treads_unchanged=True,water_rise_duration_seconds=3,water_rise_height_cm=70,remaining_source_gaps=['Well_color.png','Image_0.png','Image_2.png'],unused_parts=['duplicate switch shell','three side rails without matching unfinished rails','separate well pedestal'],fallback_materials=dict(well=wood.get_path_name(),clockwork=copper.get_path_name()),backup=str(backup),map_sha256=hashlib.sha256(mp.read_bytes()).hexdigest()),ensure_ascii=False,indent=2),encoding='utf8');u.log('DELIVERED_L3_PACK_APPLIED 16 wells + fountain + switch + 2 clockworks')
