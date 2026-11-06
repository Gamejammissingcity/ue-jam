import unreal as u,json,hashlib
from pathlib import Path
R=Path(u.Paths.project_dir()).resolve();O=R/'SourceArt/L3/SoftLightingPilot';ed=u.get_editor_subsystem(u.LevelEditorSubsystem);sc=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.MaterialEditingLibrary;source=json.loads((O/'street-snapshot.json').read_text());candidate=json.loads((O/'candidate.json').read_text());rows=[];geometries={}
for mode,path in [('A',candidate['baseline']),('B',candidate['map'])]:
 assert ed.load_level(path);actors=list(sc.get_all_level_actors());labels={a.get_actor_label():a for a in actors};geometry={}
 for record in source['records']:
  a=labels[record['label']];c=a.get_component_by_class(u.StaticMeshComponent);assert c and c.static_mesh.get_path_name()==record['mesh'];assert c.is_visible();p=a.get_actor_location();s=a.get_actor_scale3d();r=a.get_actor_rotation();geometry[record['label']]=[round(x,3) for x in [p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z]]
  for i,m in enumerate(record['mats']):
   if not m:continue
   expected=candidate['material_copies'].get(m,m) if mode=='B' else m;assert c.get_material(i).get_path_name()==expected,(mode,record['label'],i,expected,c.get_material(i).get_path_name())
 for record in source.get('texts',[]):
  a=labels[record['label']];assert isinstance(a,u.TextRenderActor) and str(a.text_render.get_editor_property('text'))==record['text']
 count=sum(c.get_instance_count() for a in actors for c in a.get_components_by_class(u.InstancedStaticMeshComponent));expected=sum(len(b['transforms']) for b in source['buckets']);assert count==expected,(mode,count,expected)
 sun=next(a for a in actors if isinstance(a,u.DirectionalLight)).get_component_by_class(u.DirectionalLightComponent);pp=next(a for a in actors if isinstance(a,u.PostProcessVolume)).get_editor_property('settings');assert abs(sun.get_editor_property('intensity')-(100000 if mode=='A' else 55000))<1
 assert ('Pilot_PastelSky' in labels)==(mode=='B');assert abs(pp.get_editor_property('auto_exposure_bias')-(-14 if mode=='A' else -13.5))<.001
 geometries[mode]=geometry;rows.append(dict(mode=mode,map=path,static_geometry=len(geometry),instances=count,text_actors=len(source.get('texts',[])),sun_intensity=sun.get_editor_property('intensity'),exposure=pp.get_editor_property('auto_exposure_bias'),sky_dome='Pilot_PastelSky' in labels))
assert geometries['A']==geometries['B']
for src,dst in candidate['material_copies'].items():
 a=u.load_asset(src);b=u.load_asset(dst);assert lib.get_material_instance_texture_parameter_value(a,'BaseTexture')==lib.get_material_instance_texture_parameter_value(b,'BaseTexture')
 ta=lib.get_material_instance_vector_parameter_value(a,'Tint');tb=lib.get_material_instance_vector_parameter_value(b,'Tint');assert (ta.r,ta.g,ta.b,ta.a)==(tb.r,tb.g,tb.b,tb.a)
for filename in ['campaign-hashes.json','source-asset-hashes.json']:assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in json.loads((O/filename).read_text()).items())
(O/'validation.json').write_text(json.dumps(dict(cases=rows,geometry_and_instances_identical=True,original_textures_and_tints_preserved=True,campaign_maps_and_shared_assets_unchanged=True),indent=2));u.log('SOFT_LIGHT_PILOT_VALIDATION_OK')
