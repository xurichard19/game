"""Run with Unreal Editor's Python commandlet after the Blender export."""
from pathlib import Path
import unreal
import os
kit = Path(__file__).resolve().parent.parent / "Saved" / "Dev" / "Workshop"
names=os.getenv("BLACKTHORN_MODELS")
sources=[kit/(name+".btk") for name in names.split(",")] if names else sorted(kit.glob("*.btk"))
for source in sources:
    if not unreal.BlackthornForge.bake_model(str(source)):
        raise RuntimeError("Unreal did not save " + source.name)
    unreal.log("BLACKTHORN_MODEL " + source.stem)
    if source.stem in ("ValeHeadsman","ValePhysician"):
        if not unreal.BlackthornForge.bake_figure(str(source.with_suffix(".btr"))):
            raise RuntimeError(source.stem + " bind failed")
