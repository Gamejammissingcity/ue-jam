import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary');report={'nodes':[],'clouds':[],'visuals':[]}
def meshes(a):
 return [dict(name=c.get_name(),mesh=c.static_mesh.get_path_name() if c.static_mesh else None,visible=c.get_editor_property('visible'),collision=str(c.get_collision_enabled()),tags=[str(t) for t in c.component_tags]) for c in a.get_components_by_class(u.StaticMeshComponent)]
for a in sub.get_all_level_actors():
 if isinstance(a,(u.WMNode,u.WML2CloudPiece)):
  d=dict(name=a.get_actor_label(),position=list(a.get_actor_location().to_tuple()),meshes=meshes(a))
  for key in ['id','kind','world_filter','requires_flag','sets_flag','bEnabled','extent','index','duration','delay','display_name']:
   try:d[key]=str(a.get_editor_property(key))
   except Exception:pass
  report['nodes' if isinstance(a,u.WMNode) else 'clouds'].append(d)
 elif any(s in a.get_actor_label() for s in ['Doctor','Lever','Well','DeliveryRecord','ClueDesk']):report['visuals'].append(dict(name=a.get_actor_label(),meshes=meshes(a),tags=[str(t) for t in a.tags]))
try:exec(compile((r/'Scripts/ValidateL2Completion.py').read_text(encoding='utf-8-sig'),'ValidateL2Completion.py','exec'),{});report['completion_configuration']=True
except Exception as e:report['completion_configuration']=str(e)
out=r/'Artifacts/L2ReplacementAcceptance/interaction-audit.json';out.write_text(json.dumps(report,indent=2));u.log('L2_INTERACTION_AUDIT_OK')
