"""Restore warm red foliage accents using the existing three-band art-test style."""
import hashlib,json,math
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/WarmNature';OUT.mkdir(parents=True,exist_ok=True)
DEST='/Game/Art/L1/Materials/NatureCel/WarmPalette'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
lib=unreal.MaterialEditingLibrary
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
formal=ROOT/'Content/WaterMirrorTown/Levels/L1/L1_BrokenBridge.umap'
before_hash=hashlib.sha256(formal.read_bytes()).hexdigest()
actors=list(scene.get_all_level_actors())
def signature(a):
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 p=a.get_actor_location();q=a.get_actor_rotation();z=a.get_actor_scale3d()
 return [p.x,p.y,p.z,q.pitch,q.yaw,q.roll,z.x,z.y,z.z,a.get_actor_enable_collision(),str(c.get_collision_enabled()) if c else '',[str(t) for t in a.tags]]
protected={a.get_name():signature(a) for a in actors if isinstance(a,(unreal.WMNode,unreal.PlayerStart)) or a.actor_has_tag('GameplayCollisionProxy')}
palettes={
 'Rust':[(.56,.165,.085),(.32,.065,.043),(.14,.035,.034)],
 'Terracotta':[(.63,.255,.115),(.39,.115,.065),(.19,.055,.043)],
 'Ochre':[(.54,.40,.12),(.31,.235,.075),(.14,.12,.045)],
 'Sage':[(.32,.43,.16),(.16,.265,.085),(.07,.135,.047)],
 'CoolGreen':[(.19,.37,.215),(.075,.22,.12),(.035,.11,.065)],
 'Olive':[(.36,.45,.09),(.17,.275,.045),(.075,.14,.025)]}
mats={}
for kind,source in [('Tree','MI_Nature_Leaves_NormalTree'),('Bush','MI_Nature_Leaves_TwistedTree')]:
 for name,colors in palettes.items():
  path=DEST+'/MI_'+kind+'_'+name
  mi=assets.load_asset(path) if assets.does_asset_exist(path) else assets.duplicate_asset('/Game/Art/L1/Materials/NatureCel/'+source,path)
  for key,color in zip(['BrightColor','MiddleColor','DarkColor'],colors):lib.set_material_instance_vector_parameter_value(mi,key,unreal.LinearColor(*color,1))
  for key,value in dict(ToneCount=3,TextureColorStrength=0,TextureDetailStrength=0,PaintPatchStrength=.085,PaintScaleCm=105 if kind=='Tree' else 55,PaintBreakup=.30,CanopyNormalBlend=.45,DarkThreshold=.50,LightThreshold=.78,EdgeSoftness=.012).items():lib.set_material_instance_scalar_parameter_value(mi,key,value)
  lib.update_material_instance(mi);assert assets.save_loaded_asset(mi);mats[kind,name]=mi

# Broad green masses surround a few separate warm focal groups; no random confetti.
red_centers=[(2760,-750),(-3000,-1600),(2800,1800)]
bush_centers=[(2440,-380),(2310,-1930),(-2700,-1450),(2780,1250)]
records=[]
for a in actors:
 c=a.get_component_by_class(unreal.StaticMeshComponent)
 if not c or not c.static_mesh or not c.get_editor_property('visible') or a.get_editor_property('hidden'):continue
 mesh=c.static_mesh.get_name()
 kind='Tree' if mesh.startswith('SM_CommonTree_') else 'Bush' if mesh.startswith('SM_Bush_Common') else None
 if not kind:continue
 p=a.get_actor_location();dist=min(math.hypot(p.x-x,p.y-y) for x,y in (red_centers if kind=='Tree' else bush_centers))
 if dist<(460 if kind=='Tree' else 280):name='Rust' if p.y>0 else 'Terracotta'
 elif dist<(900 if kind=='Tree' else 510):name='Ochre'
 else:name=['Sage','CoolGreen','Olive'][int(math.floor((p.x+4200)/1250)+math.floor((p.y+3800)/1600))%3]
 slots=[]
 for i,slot in enumerate(c.static_mesh.static_materials):
  slotname=str(slot.get_editor_property('imported_material_slot_name'))
  if not slotname.startswith('Leaves'):continue
  old=c.get_material(i);slots.append(dict(index=i,before=old.get_path_name() if old else '',after=mats[kind,name].get_path_name()));c.set_material(i,mats[kind,name])
 if slots:records.append(dict(actor=a.get_actor_label(),kind=kind,palette=name,position=[p.x,p.y,p.z],slots=slots))
assert len([x for x in records if x['kind']=='Tree'])==77
assert len([x for x in records if x['kind']=='Bush'])==129
assert all(signature(a)==protected[a.get_name()] for a in actors if a.get_name() in protected)
assert ed.save_current_level()
assert hashlib.sha256(formal.read_bytes()).hexdigest()==before_hash
report=dict(records=records,counts={kind:{name:sum(x['kind']==kind and x['palette']==name for x in records) for name in palettes} for kind in ['Tree','Bush']},protected_actors=len(protected),formal_unchanged=True,formal_sha256=before_hash,geometry_changed=False,collision_changed=False,notes='Restore red appearance on existing replacement trees/bush clumps, not hidden primitive blockout geometry; shared source materials untouched.')
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
unreal.log('WARM_NATURE_OK '+json.dumps(report['counts']))
