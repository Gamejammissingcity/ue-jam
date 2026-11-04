import unreal as u,json
from pathlib import Path
r=Path(u.Paths.project_dir()).resolve();ls=u.get_editor_subsystem(u.LevelEditorSubsystem);sub=u.get_editor_subsystem(u.EditorActorSubsystem);assert ls.load_level('/Game/WaterMirrorTown/Levels/L2/L2_Apothecary')
changed=[]
for a in sub.get_all_level_actors():
 if a.actor_has_tag('L2TownExtension') and a.get_actor_label().startswith('L2Town_Mountain'):
  a.set_actor_hidden_in_game(True);a.static_mesh_component.set_visibility(False);changed.append(a.get_actor_label())
assert len(changed)==32,len(changed)
assert ls.save_current_level()
p=r/'SourceArt/L2/PCGBuildings/background-town-report.json';d=json.loads(p.read_text());d['mountain_rendering_disabled']=changed;d['mountain_assets_retained']=True;p.write_text(json.dumps(d,indent=2));u.log('L2_TOWN_BACKGROUND_ONLY_OK '+str(len(changed)))
