"""Read-only background inventory for the L1 valley extension."""
import json
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir()).resolve()
out=root/'SourceArt/L1/TGJ_L1_20261102/OpenValley'
out.mkdir(parents=True,exist_ok=True)
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
records=[]
def xyz(v):return [v.x,v.y,v.z]
for a in scene.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    p=a.get_actor_rotation()
    origin,extent=a.get_actor_bounds(False)
    records.append(dict(name=a.get_name(),label=a.get_actor_label(),type=a.get_class().get_name(),
        position=xyz(a.get_actor_location()),rotation=[p.pitch,p.yaw,p.roll],scale=xyz(a.get_actor_scale3d()),
        bounds_origin=xyz(origin),bounds_extent=xyz(extent),tags=[str(t) for t in a.tags],
        hidden=a.get_editor_property('hidden'),collision=a.get_actor_enable_collision(),
        visible=c.get_editor_property('visible') if c else None,
        collision_mode=str(c.get_collision_enabled()) if c else '',
        mesh=c.static_mesh.get_path_name() if c and c.static_mesh else '',
        materials=[c.get_material(i).get_path_name() if c.get_material(i) else '' for i in range(c.get_num_materials())] if c else []))
(out/'inventory-before.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
unreal.log('L1_VALLEY_INVENTORY_OK '+str(len(records)))
