import unreal as u,json
from pathlib import Path
ROOT=Path(u.Paths.project_dir()).resolve();OUT=ROOT/'SourceArt/L3/FountainPrototype'
system=u.load_asset('/Niagara/DefaultAssets/Templates/Systems/FountainLightweight');assert system
def read(o,p):
 try:return o.get_editor_property(p)
 except Exception as e:return 'ERROR '+str(e)
children=[o for o in u.ObjectIterator() if system.get_path_name() in o.get_path_name() and o!=system]
rows=[]
for o in children:
 name=o.get_class().get_name()
 if 'StatelessEmitter' not in name or name.endswith('Template'):continue
 r=dict(path=o.get_path_name(),type=name)
 for p in ['Modules','modules','SpawnInfos','spawn_infos','RendererProperties','renderer_properties','EmitterState','emitter_state']:r[p]=str(read(o,p))
 for p in ['Modules','modules']:
  mods=read(o,p)
  if not isinstance(mods,str):
   r['module_details']=[dict(type=m.get_class().get_name(),path=m.get_path_name(),props={p:str(read(m,p)) for p in ['lifetime_distribution','sprite_size_distribution','cone_velocity_distribution','cone_angle','velocity_type','shape_primitive','sphere_radius','cylinder_radius','cylinder_height','gravity_distribution','color_distribution']}) for m in mods];break
 rows.append(r)
(OUT/'niagara-template-audit.json').write_text(json.dumps(dict(handles_raw=str(read(system,'EmitterHandles')),children=[dict(path=o.get_path_name(),type=o.get_class().get_name()) for o in children][:70],emitters=rows),indent=2))
u.log('FOUNTAIN_NIAGARA_DEEP_INSPECT_OK')
