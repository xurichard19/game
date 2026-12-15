"""Bake the two primary item sound banks in Blender, then import in Unreal."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SidearmSound import main

main(automatic=True)
