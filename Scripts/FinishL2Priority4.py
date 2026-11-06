"""Priority 4: cool aerial perspective and less repetitive painted clouds; no exposure change."""
import unreal as u,json,math,time,traceback,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();out=R/'SourceArt/L2/Priority4';out.mkdir(parents=True,exist_ok=True);ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);ae=u.get_editor_subsystem(u.EditorAssetSubsystem);lib=u.MaterialEditingLibrary
assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
bak=R/'Artifacts/L2_before_priority4.umap'
if not bak.exists():bak.write_bytes((R/'Content/WaterMirrorTown/Levels/L2/L2_Apothecary.umap').read_bytes())
actors=list(sub.get_all_level_actors());protected={a.get_name():(a.get_actor_transform(),a.get_actor_enable_collision()) for a in actors if isinstance(a,(u.WMNode,u.WML2CloudPiece,u.PlayerStart))}
pp=next(a for a in actors if a.get_actor_label()=='L2_L1MatchedWarmExposure');exposure=pp.get_editor_property('settings').copy();light_before=[(a.get_name(),a.get_actor_rotation(),a.get_component_by_class(u.DirectionalLightComponent).intensity) for a in actors if isinstance(a,u.DirectionalLight)]
def atmosphere(m):
 node=lib.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR);wp=lib.create_material_expression(m,u.MaterialExpressionWorldPosition);cam=lib.create_material_expression(m,u.MaterialExpressionCameraPositionWS)
 tint=lib.create_material_expression(m,u.MaterialExpressionCustom);tint.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3);ins=[]
 for name in ['Color','P','Camera']:
  i=u.CustomInput();i.set_editor_property('input_name',name);ins.append(i)
 tint.set_editor_property('inputs',ins);tint.set_editor_property('code','float f=smoothstep(3500,14500,length(P-Camera));float gray=dot(Color,float3(.2126,.7152,.0722));float3 c=lerp(Color,gray.xxx,f*.38);return lerp(c,float3(.42,.55,.65),f*.16);')
 assert lib.connect_material_expressions(node,'RGB' if isinstance(node,u.MaterialExpressionTextureSample) else '',tint,'Color');lib.connect_material_expressions(wp,'',tint,'P');lib.connect_material_expressions(cam,'',tint,'Camera');lib.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
 haze=lib.create_material_expression(m,u.MaterialExpressionCustom);haze.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3);ins=[]
 for name in ['P','Camera']:
  i=u.CustomInput();i.set_editor_property('input_name',name);ins.append(i)
 haze.set_editor_property('inputs',ins);haze.set_editor_property('code','float f=smoothstep(3500,14500,length(P-Camera));return float3(.32,.46,.58)*f*1200;');lib.connect_material_expressions(wp,'',haze,'P');lib.connect_material_expressions(cam,'',haze,'Camera');lib.connect_material_property(haze,'',u.MaterialProperty.MP_EMISSIVE_COLOR);lib.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES);lib.recompile_material(m);ae.save_loaded_asset(m,only_if_is_dirty=False)
cache={};updated=0
for tag,graphpath in [('L2PCGBackgroundTown','PCG_L2_BackgroundTown'),('L2PCGFrontTown','PCG_L2_FrontBackground'),('L2PCGTownEnclosure','PCG_L2_TownEnclosure')]:
 v=next(a for a in actors if a.actor_has_tag(tag));g=ae.load_asset('/Game/Art/L2/PCGBuildings/'+graphpath)
 def faded(old):
  if '/Atmosphere/' in old.get_path_name():return old
  key=old.get_path_name()
  if key not in cache:
   path='/Game/Art/L2/Atmosphere/M_Haze_'+old.get_name();m=ae.load_asset(path)
   if not m:m=ae.duplicate_asset(key,path);atmosphere(m)
   cache[key]=m
  return cache[key]
 for n in g.nodes:
  settings=n.get_settings()
  if not isinstance(settings,u.PCGStaticMeshSpawnerSettings):continue
  selector=settings.get_editor_property('mesh_selector_parameters');entries=list(selector.get_editor_property('mesh_entries'))
  for e in entries:
   desc=e.get_editor_property('descriptor');mesh=desc.get_editor_property('static_mesh');mats=list(desc.get_editor_property('override_materials')) or [mesh.get_material(i) for i in range(len(mesh.static_materials))];desc.set_editor_property('override_materials',[faded(m) for m in mats]);e.set_editor_property('descriptor',desc)
  selector.set_editor_property('mesh_entries',entries)
 ae.save_loaded_asset(g,only_if_is_dirty=False)
 for c in v.get_components_by_class(u.InstancedStaticMeshComponent):
  if not c.static_mesh:continue
  for i in range(c.get_num_materials()):
   old=c.get_material(i)
   if old:c.set_material(i,faded(old));updated+=1
# Gable closures share one material, so fade it by actual distance as well.
gable=ae.load_asset('/Game/Art/L2/Detail/Materials/M_Detail_GablePlaster')
if not isinstance(lib.get_material_property_input_node(gable,u.MaterialProperty.MP_BASE_COLOR),u.MaterialExpressionCustom):atmosphere(gable)
# Retain foreground visibility; stronger aerial perspective begins beyond the main courtyard.
fog=next(a for a in actors if isinstance(a,u.ExponentialHeightFog));fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
for key,value in [('fog_density',.0085),('fog_height_falloff',.075),('start_distance',2800),('fog_max_opacity',.55),('fog_cutoff_distance',200000),('fog_inscattering_luminance',u.LinearColor(.45,.62,.74,1))]:fc.set_editor_property(key,value)
# Keep the reliable seam-free analytic cloud method; vary its lobes and soften small contour changes.
s=(R/'Scripts/RefineL2Sky.py').read_text(encoding='utf-8-sig');s=s[:s.index('# Reuse the independent material setup')]
s=s.replace("float3(.62,.82,.94),float3(.20,.63,.86)","float3(.68,.82,.91),float3(.25,.64,.85)")
s=s.replace('float3(.105,.39,.68)','float3(.12,.43,.72)')
s=s.replace("for j,(xx,yy,sx,sy) in enumerate([(-.66,0,.48,.63),(-.24,.25,.57,.96),(.22,.34,.53,1.13),(.67,.03,.45,.68),(0,-.20,.86,.53)]):", "for j,(xx,yy,sx,sy) in enumerate([(x+.08*math.sin(i*1.7+k),y+.09*math.cos(i+k*2.1),wx*(.86+.20*math.sin(i*.8+k)),wy*(.88+.2*math.cos(i+k))) for k,(x,y,wx,wy) in enumerate([(-.66,0,.48,.63),(-.24,.25,.57,.96),(.22,.34,.53,1.13),(.67,.03,.45,.68),(0,-.20,.86,.53),(.92,-.05,.23,.35),(-.91,-.1,.25,.32)])]):")
s=s.replace('float grain=0;','float grain=.009*sin(x*90+sin(y*110)*1.3);').replace('smoothstep(-.065,.065,body+grain)','smoothstep(-.055,.075,body+grain)')
ns={};exec(compile(s,'L2CloudContourRefinement','exec'),ns);hlsl=ns['hlsl'];sky=ae.load_asset('/Game/Art/L2/Sky/M_L2_CyanPaintedSky');node=lib.get_material_property_input_node(sky,u.MaterialProperty.MP_EMISSIVE_COLOR);assert isinstance(node,u.MaterialExpressionCustom);node.set_editor_property('code',hlsl);lib.recompile_material(sky);ae.save_loaded_asset(sky,only_if_is_dirty=False);(out/'AtmosphericSky.hlsl').write_text(hlsl,encoding='utf8')
for a in actors:
 if a.get_name() in protected:
  t,c=protected[a.get_name()];assert a.get_actor_location()==t.translation and a.get_actor_enable_collision()==c
for name,rotation,intensity in light_before:
 a=next(a for a in actors if a.get_name()==name);assert a.get_actor_rotation()==rotation and a.get_component_by_class(u.DirectionalLightComponent).intensity==intensity
assert ls.save_current_level();(out/'report.json').write_text(json.dumps(dict(background_materials=len(cache),updated_instance_material_slots=updated,fade_start_cm=3500,fade_end_cm=14500,fog_density=.0085,fog_start_cm=2800,cloud_contours='asymmetric lobes and subtle edge modulation',sun_and_center_lights_unchanged=True,exposure_unchanged=True,gameplay_unchanged=True),indent=2));u.log('L2_PRIORITY4_OK materials='+str(len(cache)))
u.SystemLibrary.quit_editor()
