"""Run with Unreal Editor's Python commandlet after the Blender export."""
from pathlib import Path
import unreal
kit = Path(__file__).resolve().parent.parent / "Saved" / "Dev" / "Workshop"
for source in sorted(kit.glob("*.btk")):
    if not unreal.BlackthornForge.bake_model(str(source)):
        raise RuntimeError("Unreal did not save " + source.name)
    unreal.log("BLACKTHORN_MODEL " + source.stem)
