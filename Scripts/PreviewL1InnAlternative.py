"""Import CC0 inn candidates; preview the primary candidate without saving the map."""
import json
import sys
import time
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve();sys.path.insert(0,str(ROOT/'Scripts'))
from L1StructureMaterials import build
OUT=ROOT/'SourceArt/L1/TGJ_L1_20261102/Structures'
ed=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem);scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);eu=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert ed.load_level('/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration')
assets=unreal.get_editor_subsystem(unreal.EditorAssetSubsystem);mats=build()
dest='/Game/Art/L1/Meshes/StructureRepair'
opt=unreal.FbxImportUI();opt.import_mesh=True;opt.import_as_skeletal=False;opt.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
opt.automated_import_should_detect_type=False;opt.import_materials=False;opt.import_textures=False
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
records=[]
for name in ['Inn']:
    path=dest+'/SM_CC0_'+name
    if not assets.does_asset_exist(path):
        task=unreal.AssetImportTask();task.filename=str(ROOT/'SourceArt/Quaternius/MedievalVillage'/(name+'.fbx'))
        task.destination_path=dest;task.destination_name='SM_CC0_'+name;task.automated=True;task.save=True;task.options=opt
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh=unreal.load_asset(path);assert mesh
    slots=[]
    for i,slot in enumerate(mesh.static_materials):
        key=str(slot.get_editor_property('imported_material_slot_name'));assert key in mats,key
        mesh.set_material(i,mats[key]);slots.append(key)
    assets.save_loaded_asset(mesh)
    b=mesh.get_bounds();records.append(dict(name=name,origin=[b.origin.x,b.origin.y,b.origin.z],extent=[b.box_extent.x,b.box_extent.y,b.box_extent.z],slots=slots))
(OUT/'candidate-meshes.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
mesh=unreal.load_asset(dest+'/SM_CC0_Inn');b=mesh.get_bounds();k=850/(2*b.box_extent.z)
a=scene.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
a.set_actor_scale3d(unreal.Vector(k,k,k));c=a.get_component_by_class(unreal.StaticMeshComponent);c.set_static_mesh(mesh)
o,e=a.get_actor_bounds(False);a.set_actor_location(unreal.Vector(40000-o.x,-o.y,-o.z+e.z),False,False)
c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION);a.set_actor_enable_collision(False)
unreal.EditorLevelLibrary.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'ShowFlag.VisualizeSkyAtmosphere 0')
views=[((41500,0,500),'front_x'),((40000,1500,500),'front_y'),((38500,0,500),'rear_x'),((40000,-1500,500),'rear_y')]
def view(i):
    p=unreal.Vector(*views[i][0]);unreal.EditorLevelLibrary.set_level_viewport_camera_info(p,unreal.MathLibrary.find_look_at_rotation(p,unreal.Vector(40000,0,350)))
state=dict(i=0,at=time.monotonic(),busy=False);view(0)
def tick(dt):
    if state['busy']:return
    state['busy']=True
    try:
        if time.monotonic()-state['at']>(18 if state['i']==0 else 6):
            i=state['i'];unreal.SystemLibrary.execute_console_command(eu.get_editor_world(),'HighResShot 1600x900 filename="'+(OUT/('candidate_'+views[i][1]+'.png')).as_posix()+'"')
            state.update(i=i+1,at=time.monotonic())
        elif state['i'] and time.monotonic()-state['at']>3:
            if state['i']>=len(views):
                unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
            else:view(state['i'])
    except Exception:
        import traceback
        (OUT/'candidate-error.txt').write_text(traceback.format_exc(),encoding='utf-8');unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor()
    finally:state['busy']=False
handle=unreal.register_slate_post_tick_callback(tick)
