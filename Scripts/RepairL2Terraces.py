import unreal as u,json,math,time,traceback,shutil
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();out=r/'SourceArt/L2/TerraceRepair';out.mkdir(parents=True,exist_ok=True)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem)
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
if not (out/'before.umap').exists():shutil.copy2(r/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap',out/'before.umap')
def imp(name,verts,faces):
 # Explicit per-face UVs prevent stretching from missing OBJ UVs.
 lines=['o '+name]+['v %.5f %.5f %.5f'%v for v in verts];uv=[];ff=[]
 for f in faces:
  a,b,c=[verts[i-1] for i in f[:3]];ab=[b[i]-a[i] for i in range(3)];ac=[c[i]-a[i] for i in range(3)];n=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]];drop=max(range(3),key=lambda i:abs(n[i]));axes=[i for i in range(3) if i!=drop];idx=[]
  for vi in f:
   v=verts[vi-1];uv.append('vt %.5f %.5f'%(v[axes[0]]/200,v[axes[1]]/200));idx.append(str(vi)+'/'+str(len(uv)))
  ff.append('f '+' '.join(idx))
 obj=out/(name+'.obj');obj.write_text('\n'.join(lines+uv+ff));t=u.AssetImportTask();t.filename=str(obj);t.destination_path='/Game/Art/L2/Detail/Meshes';t.destination_name=name;t.automated=True;t.save=True;t.replace_existing=True;o=u.FbxImportUI();o.import_materials=False;o.import_textures=False;o.automated_import_should_detect_type=False;o.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;o.static_mesh_import_data.combine_meshes=True;o.static_mesh_import_data.auto_generate_collision=False;t.options=o;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]);assert t.imported_object_paths;return u.load_asset(t.imported_object_paths[0])
def bevel(name,dims):
 x,y,z=[v/2 for v in dims];b=min(2,z*.22,x*.05,y*.05);outline=[(-x+b,-y),(x-b,-y),(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),(-x,y-b),(-x,-y+b)];verts=[]
 for zz,inset in [(-z,b),(-z+b,0),(z-b,0),(z,b)]:
  for xx,yy in outline:verts.append((xx-math.copysign(inset,xx),yy-math.copysign(inset,yy),zz))
 faces=[]
 for ring in range(3):
  for i in range(8):a=ring*8+i+1;bb=ring*8+(i+1)%8+1;faces.append((a,bb,bb+8,a+8))
 faces.extend([tuple(range(8,0,-1)),tuple(range(25,33))]);return imp(name,verts,faces)
stone=u.load_asset('/Game/Art/L2/Detail/Materials/M_TerraceStone_World200cm');changed=[]
for a in sub.get_all_level_actors():
 label=a.get_actor_label()
 if not label.startswith(('L2P23_StoneTerrace','L2P23_TerraceCap')):continue
 assert not a.get_actor_enable_collision();c=a.static_mesh_component;b=c.static_mesh.get_bounds();s=a.get_actor_scale3d();dims=[2*b.box_extent.x*s.x,2*b.box_extent.y*s.y,2*b.box_extent.z*s.z];center,_=a.get_actor_bounds(False);mesh=bevel('SM_TerraceDetail_%02d'%len(changed),dims);c.set_static_mesh(mesh);mb=mesh.get_bounds();a.set_actor_scale3d(u.Vector(*[dims[i]/(2*[mb.box_extent.x,mb.box_extent.y,mb.box_extent.z][i]) for i in range(3)]));nc,_=a.get_actor_bounds(False);a.set_actor_location(a.get_actor_location()+center-nc,False,False);c.set_material(0,stone);c.set_collision_profile_name('NoCollision');changed.append(label)
assert len(changed)==6
# Closed staircase extrusion with beveled nosings, retaining 170x195x100 bounds.
profile=[(-97.5,0),(97.5,0),(97.5,100)]
for j in range(4,-1,-1):
 y=-97.5+j*39;z=(j+1)*20;profile.extend([(y+2,z),(y,z-2),(y,j*20)])
# Remove repeated endpoint.
if profile[-1]==profile[0]:profile.pop()
n=len(profile);verts=[(x,y,z) for x in [-85,85] for y,z in profile];faces=[]
for i in range(n):j=(i+1)%n;faces.append((i+1,j+1,j+n+1,i+n+1))
# Triangulate concave side polygons using the editor importer.
faces.extend([tuple(range(n,0,-1)),tuple(range(n+1,2*n+1))]);stairs=imp('SM_TerraceStairBeveled',verts,faces);cheek=bevel('SM_TerraceStairCheek',(100,100,100))
g=ae.load_asset('/Game/Art/L2/Detail/PCG_L2_StairAndFacadeDetail');records=[]
for node in g.nodes:
 st=node.get_settings()
 if not isinstance(st,u.PCGStaticMeshSpawnerSettings):continue
 sel=st.get_editor_property('mesh_selector_parameters');entries=list(sel.get_editor_property('mesh_entries'))
 for e in entries:
  d=e.get_editor_property('descriptor');m=d.get_editor_property('static_mesh');path=str(m);records.append(path)
  if 'SM_ClosedStoneStair' in path:d.set_editor_property('static_mesh',stairs);e.set_editor_property('descriptor',d)
 sel.set_editor_property('mesh_entries',entries)
ae.save_loaded_asset(g,only_if_is_dirty=False)
v=next(a for a in sub.get_all_level_actors() if a.actor_has_tag('L2PCGStairDetail'));pc=v.get_component_by_class(u.PCGComponent);pc.cleanup_local(True);pc.generate_local(True)

assert ls.save_current_level()
(out/'report.json').write_text(json.dumps(dict(terraces_and_caps=changed,graph_meshes=records,saved=True),indent=2))
u.log('TERRACE_REPAIR_OK')
