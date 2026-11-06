"""Read-only audit of visible primitives, missing/default materials, and unfinished route art."""
import unreal as u,json,hashlib,collections
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/CloudMechanismRepair/RemainingAudit';O.mkdir(parents=True,exist_ok=True);ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);assert ed.load_level('/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze');actors=list(sc.get_all_level_actors());matcache={};rows=[];bad=[];hidden=collections.Counter()
def matinfo(m):
 if not m:return dict(path=None,default=True,textures=0)
 path=m.get_path_name()
 if path in matcache:return matcache[path]
 base=m;seen=set()
 while isinstance(base,u.MaterialInstance) and base.get_path_name() not in seen:seen.add(base.get_path_name());base=base.get_editor_property('parent')
 expressions=u.MaterialEditingLibrary.get_material_expressions(base) if isinstance(base,u.Material) else []
 d=dict(path=path,base=base.get_path_name() if base else None,default=any(s in path for s in ['WorldGridMaterial','DefaultMaterial','DefaultSurfaceMaterial']),textures=sum('TextureSample' in e.get_class().get_name() for e in expressions),custom=sum(isinstance(e,u.MaterialExpressionCustom) for e in expressions));matcache[path]=d;return d
surfaces=[]
for a in actors:
 if a.get_actor_label().startswith('L3L2_Surface_') and isinstance(a,u.StaticMeshActor) and a.static_mesh_component.is_visible():o,e=a.get_actor_bounds(False);surfaces.append((a.get_actor_label(),o,e))
for a in actors:
 for c in a.get_components_by_class(u.StaticMeshComponent):
  mesh=c.static_mesh
  if not mesh:continue
  visible=c.is_visible() and not c.get_editor_property('hidden_in_game');mats=[matinfo(c.get_material(i)) for i in range(c.get_num_materials())];primitive='/Engine/BasicShapes/' in mesh.get_path_name()
  if not visible:
   if primitive:hidden[mesh.get_name()]+=1
   continue
  p=a.get_actor_location();o,e=a.get_actor_bounds(False);row=dict(object=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),component=c.get_name(),mesh=mesh.get_path_name(),position=[p.x,p.y,p.z],bounds_center=[o.x,o.y,o.z],size=[e.x*2,e.y*2,e.z*2],materials=mats,tags=[str(t) for t in a.tags],collision=str(c.get_collision_enabled()),actor_collision=a.get_actor_enable_collision(),primitive=primitive)
  for prop in ['id','world_filter','stair_group','orientation','requires_flag','target','timed','kind']:
   try:
    v=a.get_editor_property(prop);row[prop]=v if isinstance(v,(int,float,bool,str)) else str(v)
   except Exception:pass
  if any(m['default'] for m in mats) or not mats:bad.append(row)
  if not primitive:continue
  name=row['label'];ident=row.get('id',name);covered=[]
  if isinstance(a,u.WML3Block) and not row.get('target'):
   for label,so,se in surfaces:
    if abs((so.z+se.z)-(o.z+e.z))<15 and so.x-se.x<=o.x-e.x+2 and so.x+se.x>=o.x+e.x-2 and so.y-se.y<=o.y-e.y+2 and so.y+se.y>=o.y+e.y-2:covered.append(label)
  row['covered_by_finished_surfaces']=covered
  if name=='L3_L2PaintedSky':category='finished_sky_carrier'
  elif name.startswith('L3L2_'):category='finished_ground_carrier'
  elif name=='FountainWater' or isinstance(a,u.WML3FountainVisual) or name.endswith('_Water') or name.startswith('L3Reuse_'):category='technical_water_carrier'
  elif isinstance(a,u.WML2CloudPiece):category='moving_recharge_sphere'
  elif name.startswith('L3Art_Lever_'):category='unfinished_lever'
  elif name.startswith('L3Art_Fountain_') and name!='L3Art_Fountain_Nozzle':category='unfinished_fountain_body'
  elif name=='L3Art_Fountain_Nozzle':category='finished_nozzle'
  elif name.startswith('L3Art_L3_Recharge'):category='unfinished_recharge_mount'
  elif name.startswith('L3Art_Stair'):category='unfinished_stair_bearing'
  elif name.startswith('L3Art_R5Exit_'):category='unfinished_exit_marker'
  elif name.endswith('TownFoundation'):category='unfinished_town_foundation'
  elif covered:category='gameplay_proxy_under_finished_ground'
  elif row.get('stair_group',0):category='unfinished_switchable_steps'
  elif ident.startswith('CloudEntryStairs'):category='unfinished_cloud_entry_steps'
  elif ident.startswith(('AnchorA_Permanent','AnchorB_Permanent')):category='unfinished_permanent_bridge'
  elif ident.startswith(('C0_','C1_','C2_','C3_','SupplyStable','AnchorA_Stable','AnchorB_Stable')):category='unfinished_cloud_stable_platform'
  elif ident.startswith(('Roof_','AlleyToRoof','RoofApproach')):category='unfinished_roof_route'
  else:category='other_gameplay_or_structure'
  row['category']=category;rows.append(row)
counts=dict(collections.Counter(r['category'] for r in rows));(O/'inventory.json').write_text(json.dumps(dict(map_sha256=hashlib.sha256((R/'Content/WaterMirrorTown/Levels/L3/L3_MemoryMaze.umap').read_bytes()).hexdigest(),actor_count=len(actors),counts=counts,visible_primitives=rows,visible_missing_or_default_materials=bad,hidden_primitives=dict(hidden),material_audit=matcache,read_only=True),ensure_ascii=False,indent=2));u.log('L3_PRIMITIVE_AUDIT_OK '+json.dumps(counts));u.log('VISIBLE_MISSING_DEFAULT_MATERIALS '+str(len(bad)))
