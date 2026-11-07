import unreal as u, math, json, shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve(); out=r/'SourceArt/L2/PropDetailRepair';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'L2_before_repair.umap')
# Closed chamfered block, normalized to the original 100cm cube bounds.
outline=[(-46,-50),(46,-50),(50,-46),(50,46),(46,50),(-46,50),(-50,46),(-50,-46)]
verts=[(x*s,y*s,z) for z,s in [(-50,.94),(-47,1),(47,1),(50,.94)] for x,y in outline]
faces=[]
for ring in range(3):
 for i in range(8):
  a=ring*8+i+1;b=ring*8+(i+1)%8+1;faces.append((a,b,b+8,a+8))
faces.extend([tuple(range(8,0,-1)),tuple(range(25,33))])
obj=out/'SM_ChamferedDetailBlock.obj';obj.write_text('\n'.join(['o DetailBlock']+['v %f %f %f'%v for v in verts]+['f '+' '.join(map(str,f)) for f in faces]))
t=u.AssetImportTask();t.filename=str(obj);t.destination_path='/Game/Art/L2/Detail/Meshes';t.destination_name='SM_ChamferedDetailBlock';t.automated=True;t.save=True;t.replace_existing=True
o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.import_as_skeletal=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);assert t.imported_object_paths
block=u.load_asset(t.imported_object_paths[0]);log=u.load_asset('/Game/Art/L1/Supplement/Meshes/Longwood/SM_L1Supp_Log');assert block and log
changed=[]
for a in sub.get_all_level_actors():
 label=a.get_actor_label()
 if not label.startswith(('L2P23_StackedFirewood','L2P23_StoneTerrace','L2P23_TerraceCap')):continue
 c=a.static_mesh_component;assert not a.get_actor_enable_collision()
 center,ext=a.get_actor_bounds(False);rot=a.get_actor_rotation()
 if 'Firewood' in label:
  mesh=log;b=mesh.get_bounds();dims=[b.box_extent.x*2,b.box_extent.y*2,b.box_extent.z*2];axis=max(range(3),key=lambda i:dims[i]);rot=u.Rotator(pitch=0 if axis==0 else 90 if axis==2 else 0,yaw=90 if axis==1 else 0,roll=0);sizes=[20,20,20];sizes[axis]=85
  c.set_editor_property('override_materials',[])
 else:mesh=block;old=c.static_mesh.get_bounds();s=a.get_actor_scale3d();sizes=[old.box_extent.x*2*s.x,old.box_extent.y*2*s.y,old.box_extent.z*2*s.z]
 b=mesh.get_bounds();scale=u.Vector(sizes[0]/(2*b.box_extent.x),sizes[1]/(2*b.box_extent.y),sizes[2]/(2*b.box_extent.z));c.set_static_mesh(mesh);a.set_actor_rotation(rot,False);a.set_actor_scale3d(scale)
 newcenter,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+center-newcenter,False,False);c.set_collision_profile_name('NoCollision');changed.append(label)
assert changed
# Replace only cosmetic stone trim branches; structural walls and collisions remain intact.
g=u.load_asset('/Game/Art/L2/Detail/PCG_L2_StairAndFacadeDetail');branches=0
for n in g.nodes:
 s=n.get_settings()
 if not isinstance(s,u.PCGStaticMeshSpawnerSettings):continue
 sel=s.get_editor_property('mesh_selector_parameters');entries=list(sel.get_editor_property('mesh_entries'))
 for e in entries:
  d=e.get_editor_property('descriptor');m=d.get_editor_property('static_mesh');mats=d.get_editor_property('override_materials')
  if m and m.get_path_name().startswith('/Engine/BasicShapes/Cube') and any(x and 'TerraceStone' in x.get_name() for x in mats):d.set_editor_property('static_mesh',block);e.set_editor_property('descriptor',d);branches+=1
 sel.set_editor_property('mesh_entries',entries)
u.EditorAssetLibrary.save_loaded_asset(g)
for a in sub.get_all_level_actors():
 if a.actor_has_tag('L2PCGStepDetail'):
  pc=a.get_component_by_class(u.PCGComponent)
  if pc:pc.cleanup_local(True);pc.generate_local(True)
assert ls.save_current_level()
(out/'report.json').write_text(json.dumps(dict(actors=changed,stone_trim_branches=branches),indent=2));u.log('L2_DETAIL_REPAIR_OK '+str(len(changed)));u.SystemLibrary.quit_editor()
