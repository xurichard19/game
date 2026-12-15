"""Import the downmixed CC0 recording as a looping spatial sound."""
from pathlib import Path
import unreal as ue

assets = ue.EditorAssetLibrary
task = ue.AssetImportTask()
task.filename = str(Path(__file__).resolve().parents[1]/"Saved/Dev/WyndSources/WyndFire.wav")
task.destination_path = "/Game/Audio"
task.automated = True
task.replace_existing = True
task.save = False
ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
sound = assets.load_asset("/Game/Audio/WyndFire")
sound.set_editor_property("looping", True)
assert sound.get_editor_property("looping")
assert assets.save_loaded_asset(sound, only_if_is_dirty=False)
ue.log("WYND_SOUND " + sound.get_path_name())
