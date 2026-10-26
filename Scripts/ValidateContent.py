"""Load foundation assets and maps using the real UE asset loader."""
import unreal

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
for name in ("BP_JamGameInstance", "BP_JamPlayerController", "BP_JamSaveGame", "BP_JamGameMode"):
    path = "/Game/Jam/Core/" + name
    bp = assets.load_asset(path)
    if not bp or not bp.generated_class():
        raise RuntimeError("Missing or uncompiled blueprint: " + path)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
mode = assets.load_asset('/Game/Jam/Core/BP_JamGameMode')
defaults = unreal.get_default_object(mode.generated_class())
if defaults.get_editor_property('default_pawn_class') != unreal.SpectatorPawn.static_class():
    raise RuntimeError('Unexpected bootstrap pawn')
if defaults.get_editor_property('player_controller_class').get_name() != 'BP_JamPlayerController_C':
    raise RuntimeError('Unexpected player controller')
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
for path in ("/Game/Jam/Maps/L_Bootstrap", "/Game/Jam/Sandbox/Programmer/L_Programmer"):
    if not levels.load_level(path):
        raise RuntimeError("Cannot load " + path)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    if not any(isinstance(actor, unreal.PlayerStart) for actor in actors):
        raise RuntimeError("No PlayerStart: " + path)
unreal.log("JAM_VALIDATE_OK")
