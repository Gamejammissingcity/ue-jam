"""PIE UI verification. Run with -WMTestUI -WMSaveSlot=__HandoffUI_<unique id>.

Never saves maps or calls SaveGame/ContinueGame. Uses an isolated test slot, backs
up input configuration, restores it, and verifies existing save-file hashes.
CloseLayoutPage is not reflected: history/options are capture-only and checked
last, without pretending that Python has clicked their Slate buttons.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import time
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir()).resolve()
RUN = time.strftime("%Y%m%d-%H%M%S")
OUT = ROOT / "Artifacts" / "UIHandoffVerification" / RUN
BACKUP = ROOT / "Backups" / ("UIHandoff-" + RUN)
FORMAL = "/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge"
TITLE = "/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration"
OUT.mkdir(parents=True, exist_ok=True)
BACKUP.mkdir(parents=True, exist_ok=True)
editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
worlds = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
report = {"status": "running", "checks": [], "screenshots": [], "backup": str(BACKUP),
          "limits": ["History/options screenshots do not assert Slate button hit areas.",
                     "This script does not verify L2/L3 skill gameplay or save/load.",
                     "WMTestUI suppresses automatic title redirect; the test explicitly opens its title URL."]}
state = {"phase": "init", "since": time.monotonic(), "handle": None,
         "pc": None, "keys": None, "config": {}, "saves": {}, "failed": False}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_inventory():
    folder = ROOT / "Saved" / "SaveGames"
    return {str(p.relative_to(ROOT)): digest(p) for p in folder.rglob("*") if p.is_file()}


def config_paths():
    folder = ROOT / "Saved" / "Config"
    paths = set(folder.rglob("Game.ini")) | set(folder.rglob("GameUserSettings.ini"))
    for platform in ("Windows", "WindowsEditor"):
        for name in ("Game.ini", "GameUserSettings.ini"):
            paths.add(folder / platform / name)
    return sorted(paths)


def backup_config():
    for path in config_paths():
        rel = str(path.relative_to(ROOT))
        entry = {"existed": path.is_file(), "backup": None}
        if path.is_file():
            backup = BACKUP / rel
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, backup)
            entry.update(backup=str(backup), sha256=digest(path))
        state["config"][rel] = entry
    (BACKUP / "config-manifest.json").write_text(
        json.dumps(state["config"], ensure_ascii=False, indent=2), encoding="utf-8")


def restore_config():
    # Restore only the exact input/settings files recorded before the test.
    for rel, entry in state["config"].items():
        path = ROOT / rel
        assert path.resolve().is_relative_to(ROOT / "Saved" / "Config")
        if entry["existed"]:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(entry["backup"], path)
            assert digest(path) == entry["sha256"], "Config restoration mismatch: " + rel
        elif path.is_file():
            path.unlink()


def check(ok, name, **details):
    report["checks"].append({"name": name, "passed": bool(ok), **details})
    assert ok, name
    unreal.log("WM_HANDOFF_UI_CHECK " + name)


def advance(phase):
    state.update(phase=phase, since=time.monotonic())


def prop(obj, name):
    return obj.get_editor_property(name)


def current():
    world = worlds.get_game_world()
    director = unreal.GameplayStatics.get_actor_of_class(world, unreal.WMDirector) if world else None
    pc = unreal.GameplayStatics.get_player_controller(world, 0) if world else None
    return world, director, pc


def shot(world, name):
    path = OUT / ("UIHandoff-" + name + ".png")
    unreal.SystemLibrary.execute_console_command(world, 'Shot showui filename="' + path.as_posix() + '"')
    report["screenshots"].append(str(path))


def key(name):
    result = unreal.Key()
    result.set_editor_property("key_name", unreal.Name(name))
    return result


def key_name(value):
    return str(value.get_editor_property("key_name"))


def restore_keys():
    pc, original = state["pc"], state["keys"]
    if pc and original:
        # Both temporary keys are chosen to differ from both original keys.
        assert pc.rebind_ui_key("Interact", original[0]), "Restore interaction key failed"
        assert pc.rebind_ui_key("Notebook", original[1]), "Restore notebook key failed"
        state["keys"] = None


def finish(failed=False, error=""):
    if state["phase"] == "cleanup":
        return
    state["failed"] = failed
    if error:
        report["error"] = error
        unreal.log_error(error)
    try:
        restore_keys()
    except Exception:
        state["failed"] = True
        report["key_restore_error"] = traceback.format_exc()
    editor.editor_request_end_play()
    advance("cleanup")


def tick(_):
    try:
        elapsed = time.monotonic() - state["since"]
        phase = state["phase"]
        assert elapsed < 90, "Timed out in " + phase
        world, director, pc = current()
        if phase == "launch" and elapsed > 1:
            editor.editor_request_begin_play()
            advance("formal_boot")
        elif phase == "formal_boot" and world and director and pc:
            check("L1_BrokenBridge" in world.get_path_name(), "Formal L1 starts PIE")
            unreal.GameplayStatics.open_level(world, unreal.Name(TITLE), True, "WMTitlePreview")
            advance("title")
        elif phase == "title" and world and director and pc and "L1_ArtIntegration" in world.get_path_name():
            if not isinstance(pc.get_view_target(), unreal.CameraActor) or elapsed < 3:
                return
            check(prop(director, "main_menu"), "Boat title menu is active")
            shot(world, "01-BoatTitle")
            advance("title_shot")
        elif phase == "title_shot" and elapsed > 1:
            director.start_game()
            advance("formal_game")
        elif phase == "formal_game" and world and director and pc and "L1_BrokenBridge" in world.get_path_name():
            if not pc.get_controlled_pawn() or elapsed < 1:
                return
            check(not prop(director, "main_menu") and pc.get_view_target() == pc.get_controlled_pawn(),
                  "Start game returns to formal L1 and player camera")
            check(isinstance(pc.get_hud(), unreal.WMHUD), "Handoff HUD exists")
            state["pc"] = pc
            original = (key(key_name(prop(pc, "interaction_key"))), key(key_name(prop(pc, "notebook_key"))))
            state["keys"] = original
            names = {key_name(k) for k in original}
            alternatives = [n for n in ("F", "K", "L", "H") if n not in names]
            interact, notebook = key(alternatives[0]), key(alternatives[1])
            check(pc.rebind_ui_key("Interact", interact), "Interaction key can be rebound")
            check(pc.rebind_ui_key("Notebook", notebook), "Notebook key can be rebound")
            check(key_name(prop(pc,"interaction_key")) == alternatives[0] and
                  key_name(prop(pc,"notebook_key")) == alternatives[1], "Rebound values are reflected")
            check(not pc.rebind_ui_key("Interact", notebook), "Duplicate UI key is rejected")
            check(not pc.rebind_ui_key("Interact", key("W")), "Movement key is protected")
            shot(world, "02-ReboundHUD")
            advance("rebind_shot")
        elif phase == "rebind_shot" and elapsed > 1:
            restore_keys()
            check(not str(prop(director,"notice")), "Notification queue begins empty")
            state["first"] = "提示一：已记录线索，请在笔记查看。"
            state["second"] = "提示二：新目标已更新。"
            director.notify(state["first"], 2.0)
            director.notify(state["first"], 2.0)
            director.notify(state["second"], 2.0)
            director.notify(state["second"], 2.0)
            check(str(prop(director,"notice")) == state["first"], "Queued notice does not overwrite current notice")
            shot(world, "03-Notification")
            advance("notice_shot")
        elif phase == "notice_shot" and elapsed > .25:
            director.call_method("Journal")
            check(prop(director,"journal"), "Notebook opens")
            shot(world, "04-Notebook")
            advance("journal_hold")
        elif phase == "journal_hold" and elapsed > 2.5:
            check(str(prop(director,"notice")) == state["first"], "Notebook preserves notification lifetime")
            director.call_method("Journal")
            check(not prop(director,"journal"), "Notebook returns to gameplay")
            state["notice_resumed"] = unreal.GameplayStatics.get_time_seconds(world)
            advance("notice_second")
        elif phase == "notice_second":
            notice = str(prop(director,"notice"))
            assert notice in (state["first"],state["second"]), "Notification queue skipped second message"
            if notice == state["second"]:
                took = unreal.GameplayStatics.get_time_seconds(world)-state["notice_resumed"]
                check(took < 3.3, "Duplicate current notice is not replayed", seconds=took)
                state["second_started"] = unreal.GameplayStatics.get_time_seconds(world)
                shot(world, "05-SecondNotification")
                advance("notice_clear")
        elif phase == "notice_clear":
            notice = str(prop(director,"notice"))
            assert notice in (state["second"], ""), "Old notification replayed"
            if not notice:
                took = unreal.GameplayStatics.get_time_seconds(world)-state["second_started"]
                check(took < 3.3, "Duplicate pending notice is not replayed", seconds=took)
                director.escape()
                check(prop(director,"paused") and unreal.GameplayStatics.is_game_paused(world), "Pause opens and pauses game")
                shot(world, "06-Pause")
                advance("pause_hold")
        elif phase == "pause_hold" and elapsed > 1:
            director.escape()
            check(not prop(director,"paused") and not unreal.GameplayStatics.is_game_paused(world), "Pause returns to gameplay")
            # Use A's authored interaction test position, rather than a new map or synthetic NPC.
            owner = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WMNode)
                         if str(prop(a,"id")) == "Owner")
            step = next(s for s in prop(director,"test_route")
                        if str(prop(s,"node")) == "Owner" and str(prop(s,"action")) == "use")
            pawn = pc.get_controlled_pawn()
            state["original_transform"] = pawn.get_actor_transform()
            pawn.set_actor_location(prop(step,"position"), False, True)
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(
                pawn.get_actor_location(), owner.get_actor_location()))
            advance("owner_setup")
        elif phase == "owner_setup" and elapsed > .25:
            owner = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WMNode)
                         if str(prop(a,"id")) == "Owner")
            director.use_node(owner)
            check(bool(str(prop(director,"dialogue"))), "Authored innkeeper dialogue opens")
            topics = director.available_topics()
            check(bool(topics), "Authored dialogue topics are present")
            state["topic"] = prop(topics[0],"id")
            shot(world, "07-InnkeeperDialogue")
            advance("dialogue_hold")
        elif phase == "dialogue_hold" and elapsed > 1:
            director.select_topic(state["topic"])
            check(bool(str(prop(director,"dialogue"))), "Dialogue topic selection updates dialogue")
            director.close_dialogue(False)
            check(not str(prop(director,"dialogue")), "Dialogue closes to gameplay")
            pawn = pc.get_controlled_pawn()
            pawn.set_actor_transform(state["original_transform"], False, True)
            director.call_method("Journal")
            pc.get_hud().call_method("OpenHistory")
            shot(world, "08-DialogueHistory")
            advance("history_hold")
        elif phase == "history_hold" and elapsed > 1:
            # Native LayoutPage is not reflected. Switch via the public OpenOptions API;
            # leave this final page through EndPIE rather than fabricating key input.
            director.escape()
            director.escape()
            check(prop(director,"paused"), "Pause can open after history notebook is closed")
            pc.get_hud().call_method("OpenOptions")
            shot(world, "09-Options")
            advance("options_hold")
        elif phase == "options_hold" and elapsed > 1.5:
            finish()
        elif phase == "cleanup" and elapsed > 1:
            restore_config()
            check(save_inventory() == state["saves"], "User save files unchanged")
            # Shot appends an index in editor builds; retain the actual captured path.
            captured = []
            for expected in report["screenshots"]:
                path = Path(expected)
                matches = [path] if path.is_file() else list(path.parent.glob(path.stem + "*.png"))
                captured.append(str(matches[0]) if len(matches) == 1 else expected)
            report["screenshots"] = captured
            missing = [p for p in captured if not Path(p).is_file()]
            check(not missing, "Requested UI screenshots were produced", missing=missing)
            report["status"] = "failed" if state["failed"] else "passed"
            (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
            unreal.log("WM_HANDOFF_UI_" + report["status"].upper() + " " + str(OUT))
            unreal.unregister_slate_post_tick_callback(state["handle"])
            unreal.SystemLibrary.quit_editor()
    except Exception:
        error = traceback.format_exc()
        if state["phase"] == "cleanup":
            report.update(status="failed", cleanup_error=error)
            (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
            unreal.log_error(error)
            unreal.unregister_slate_post_tick_callback(state["handle"])
            editor.editor_request_end_play()
            unreal.SystemLibrary.quit_editor()
        else:
            finish(True,error)


try:
    command = unreal.SystemLibrary.get_command_line()
    assert re.search(r"(?:^|\s)-WMTestUI(?:\s|$)",command,re.I), "Requires -WMTestUI"
    slot = re.search(r"(?:^|\s)-WMSaveSlot=(__HandoffUI_[A-Za-z0-9_-]+)(?:\s|$)",command)
    assert slot, "Requires unique -WMSaveSlot=__HandoffUI_<id>"
    assert not re.search(r"(?:^|\s)-(?:WMTest|WMTestL[123]|WMIntegrationAudit|WMSaveResume\w+)(?:\s|$)",command,re.I), "Conflicting test mode"
    report["test_slot"] = slot.group(1)
    assert not (ROOT/"Saved"/"SaveGames"/(slot.group(1)+".sav")).exists(), "Test slot already exists"
    assert not worlds.get_game_world(), "Start from an editor without an active PIE session"
    backup_config()
    state["saves"] = save_inventory()
    assert editor.load_level(FORMAL), "Cannot load formal L1"
    advance("launch")
    state["handle"] = unreal.register_slate_post_tick_callback(tick)
    unreal.EditorPythonScripting.set_keep_python_script_alive(True)
except Exception:
    report.update(status="failed",error=traceback.format_exc())
    restore_config()
    (OUT/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    unreal.log_error(report["error"])
    editor.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()
