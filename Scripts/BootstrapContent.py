"""Run once with UE 5.7.4 PythonScript commandlet; never replace existing assets."""
import unreal

ASSETS = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def blueprint(name, parent):
    path = "/Game/Jam/Core/" + name
    if ASSETS.does_asset_exist(path):
        return ASSETS.load_asset(path)
    factory = unreal.BlueprintFactory()
    factory.set_editor_property("parent_class", parent)
    bp = TOOLS.create_asset(name, "/Game/Jam/Core", unreal.Blueprint, factory)
    if not bp:
        raise RuntimeError("Cannot create " + path)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    ASSETS.save_loaded_asset(bp)
    return bp


def main():
    for folder in ("Core", "Gameplay/Interaction", "Gameplay/World", "Gameplay/Dialogue",
                   "UI", "Data", "Art", "Rendering", "Maps", "Sandbox/Programmer"):
        ASSETS.make_directory("/Game/Jam/" + folder)
    blueprint("BP_JamGameInstance", unreal.GameInstance)
    controller = blueprint("BP_JamPlayerController", unreal.PlayerController)
    blueprint("BP_JamSaveGame", unreal.SaveGame)
    mode_exists = ASSETS.does_asset_exist('/Game/Jam/Core/BP_JamGameMode')
    mode = blueprint("BP_JamGameMode", unreal.GameModeBase)
    if not mode_exists:
        defaults = unreal.get_default_object(mode.generated_class())
        defaults.set_editor_property("player_controller_class", controller.generated_class())
        # Temporary free-flight inspection pawn; no final movement or viewpoint is assumed.
        defaults.set_editor_property("default_pawn_class", unreal.SpectatorPawn)
        ASSETS.save_loaded_asset(mode)
    for path in ("/Game/Jam/Maps/L_Bootstrap", "/Game/Jam/Sandbox/Programmer/L_Programmer"):
        if ASSETS.does_asset_exist(path):
            unreal.log("Keeping existing map: " + path)
            continue
        if not LEVELS.new_level(path):
            raise RuntimeError("Cannot create map " + path)
        floor = ACTORS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -50))
        floor.set_actor_label("Bootstrap_Floor")
        floor.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Cube"))
        floor.set_actor_scale3d(unreal.Vector(20, 20, 1))
        ACTORS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 150))
        light = ACTORS.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 600))
        light.set_actor_rotation(unreal.Rotator(-45, 20, 0), False)
        ACTORS.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 300))
        if not LEVELS.save_current_level():
            raise RuntimeError("Cannot save " + path)
    unreal.log("JAM_BOOTSTRAP_OK")


main()
